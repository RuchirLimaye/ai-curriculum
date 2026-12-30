# 02 - NoSQL and Caching: Notes

Goal: know when a non-relational store is the right tool, use Redis fluently (caching, rate limiting, queues, sessions), understand document databases like MongoDB, and design caches for LLM/RAG systems (exact and semantic caching, invalidation, stampedes).

## Contents
1. NoSQL families and when to use them
2. CAP, consistency and data modelling for NoSQL
3. Redis: data structures and commands
4. Redis patterns: cache, sessions, rate limiting, locks, queues, pub/sub, streams
5. Redis operations: persistence, memory, eviction, HA, security
6. MongoDB and document stores
7. Other stores: DynamoDB, Cassandra, Elasticsearch/OpenSearch, graph DBs, vector DBs
8. Caching fundamentals
9. Caching for LLM and RAG systems
10. Python clients and testing

---

## 1. NoSQL families and when to use them

| Family | Model | Examples | Strengths | Typical AI-system use |
|---|---|---|---|---|
| Key-value | key -> value (opaque or typed) | **Redis**, Valkey, Memcached, DynamoDB | microsecond reads, simple scaling | caches, sessions, rate limits, feature lookup, job queues |
| Document | JSON-like documents in collections | **MongoDB**, Couchbase, Firestore | flexible schema, nested data | chat histories, agent state, heterogeneous metadata |
| Wide-column | rows with dynamic columns, partitioned | Cassandra, ScyllaDB, Bigtable, HBase | massive write throughput, time series | event logs, telemetry at scale |
| Search | inverted index + scoring | **Elasticsearch/OpenSearch**, Solr | full-text, BM25, aggregations, hybrid kNN | keyword side of hybrid RAG, log search |
| Graph | nodes and edges | **Neo4j**, Neptune, Memgraph | relationship traversal | knowledge graphs, GraphRAG |
| Vector | embeddings + ANN index | Qdrant, Milvus, Weaviate, Pinecone, pgvector | similarity search | RAG retrieval (track 04) |
| Time-series | timestamped metrics | InfluxDB, TimescaleDB, Prometheus | downsampling, retention | monitoring |

Decision rule: **start with Postgres** for system-of-record data (transactions, joins, constraints). Add a specialised store when a specific access pattern needs it (sub-millisecond caching, massive writes, full-text at scale, graph traversal, large-scale vectors). Every extra store is extra operations, consistency work and failure modes.

```mermaid
flowchart TD
    A[New data need] --> B{Needs transactions, joins,<br/>constraints, ad-hoc queries?}
    B -->|yes| PG[Postgres]
    B -->|no| C{Access pattern?}
    C -->|key lookup, sub-ms, ephemeral| R[Redis]
    C -->|flexible nested documents| M[MongoDB / Postgres JSONB]
    C -->|huge write volume, known queries| CS[Cassandra / DynamoDB]
    C -->|full-text relevance, log search| ES[OpenSearch / Elasticsearch]
    C -->|multi-hop relationships| G[Neo4j]
    C -->|embedding similarity| V[pgvector / Qdrant]
```

## 2. CAP, consistency and data modelling

- **CAP**: during a network **P**artition, a distributed system must choose **C**onsistency (refuse or delay) or **A**vailability (answer, possibly stale). **PACELC** adds: Else (no partition), trade **L**atency vs **C**onsistency.
- **Consistency models**: strong/linearizable; read-your-writes; eventual (replicas converge); causal. Many NoSQL systems default to eventual consistency with tunable levels (Cassandra `QUORUM`, Mongo read/write concerns).
- **BASE** (Basically Available, Soft state, Eventually consistent) vs ACID.
- **Modelling by access pattern** (query-first design): in NoSQL you design keys/documents around the queries you will run, often duplicating data (denormalisation), because joins are limited or absent.
- **Partition/shard key** choice decides scalability: high cardinality, even distribution, matches query filters (e.g. `tenant_id#conversation_id`). Hot partitions kill throughput.
- **Embedding vs referencing** (documents): embed data read together and bounded in size (message attachments); reference unbounded or shared data (users referenced from messages).

## 3. Redis: data structures and commands

Redis is an in-memory data-structure server (single-threaded command execution, so each command is atomic). Valkey is an open-source fork with the same protocol.

| Type | Commands | Use |
|---|---|---|
| String | `SET k v EX 60 NX`, `GET`, `INCR`, `INCRBY`, `MGET`, `SETEX`, `GETDEL` | cache values, counters, locks |
| Hash | `HSET user:1 name Ada`, `HGET`, `HGETALL`, `HINCRBY` | objects/records, sessions |
| List | `LPUSH`, `RPUSH`, `LPOP`, `BRPOP q 5`, `LRANGE`, `LTRIM` | simple queues, recent-N lists |
| Set | `SADD`, `SISMEMBER`, `SMEMBERS`, `SINTER` | uniqueness, tags, dedupe |
| Sorted set | `ZADD`, `ZRANGE ... WITHSCORES`, `ZRANGEBYSCORE`, `ZREMRANGEBYSCORE`, `ZINCRBY` | leaderboards, sliding-window rate limits, delayed jobs (score = timestamp) |
| Stream | `XADD`, `XREAD`, `XGROUP CREATE`, `XREADGROUP`, `XACK`, `XPENDING` | durable event log with consumer groups |
| Bitmap / HyperLogLog | `SETBIT`, `BITCOUNT`, `PFADD`, `PFCOUNT` | compact flags, approximate unique counts |
| Geo | `GEOADD`, `GEOSEARCH` | location queries |
| JSON / Search / Vector (Redis Stack / modules) | `JSON.SET`, `FT.SEARCH`, vector fields | documents, secondary indexes, vector search |

Key commands: `EXPIRE k 60`, `TTL k`, `PERSIST`, `DEL`, `UNLINK` (async delete), `EXISTS`, `TYPE`, `SCAN 0 MATCH user:* COUNT 100` (never `KEYS *` in production: blocks the server), `INFO`, `MONITOR` (debug only), `MULTI/EXEC` (transaction), `WATCH` (optimistic locking), `EVAL`/Functions (server-side Lua, atomic), pipelining (batch round trips).

**Key naming**: `app:entity:id[:field]`, e.g. `rag:cache:v2:<sha256>`, `rl:user:42`. Include a **version** in keys so you can invalidate a whole namespace by bumping it.

## 4. Redis patterns

### Cache-aside (lazy loading)
```python
def get_user(uid):
    key = f"app:user:v1:{uid}"
    if (hit := r.get(key)) is not None:
        return json.loads(hit)
    user = db.fetch_user(uid)                      # miss -> source of truth
    r.set(key, json.dumps(user), ex=300)           # TTL bounds staleness
    return user
```

### Sessions / conversation memory
`HSET session:<id> ...` + `EXPIRE`; or a capped list `RPUSH chat:<id> msg` + `LTRIM chat:<id> -50 -1`.

### Rate limiting
| Algorithm | Redis implementation | Behaviour |
|---|---|---|
| Fixed window | `INCR rl:u:<minute>` + `EXPIRE` | simple, bursty at window edges |
| Sliding window log | sorted set of timestamps: `ZREMRANGEBYSCORE` old, `ZCARD`, `ZADD` | accurate, memory per request |
| Token bucket | hash `{tokens, ts}` updated atomically (Lua) | smooth rate + burst capacity |
| Leaky bucket | queue drained at fixed rate | smooths output |
Return HTTP `429` with `Retry-After`. Limit per user, per API key, per tenant and per model (tokens per minute for LLMs).

### Distributed lock
`SET lock:job:42 <random-token> NX PX 30000` acquire; release only if the value matches (Lua compare-and-delete). Locks with TTL avoid deadlocks when a holder dies, but are **not** a correctness guarantee under clock/pause issues; for critical sections use DB constraints or fencing tokens.

### Queues
Lists (`LPUSH` + `BRPOP`) are simple but lose in-flight jobs if a worker dies; **Streams with consumer groups** (`XREADGROUP`, `XACK`, `XAUTOCLAIM`) give at-least-once delivery. Libraries: RQ, Celery (Redis broker), Arq, Dramatiq. For heavy workloads: RabbitMQ, Kafka, SQS.

### Pub/Sub
Fire-and-forget broadcast (no persistence): notify UIs, invalidate local caches across instances. Use Streams when messages must not be lost.

### Counters, leaderboards, dedupe
`INCR`, `ZINCRBY`, `SADD seen:<id>` / `SET NX` for idempotency keys (`SET idem:<key> 1 NX EX 86400`).

## 5. Redis operations

- **Persistence**: RDB snapshots (compact, periodic, can lose recent writes), AOF (append-only log, `appendfsync everysec`), both; or none for pure cache.
- **Memory**: everything lives in RAM; set `maxmemory` and an **eviction policy**: `allkeys-lru`/`allkeys-lfu` for caches; `volatile-*` only evicts keys with TTL; `noeviction` for queues/data that must not disappear (writes fail when full).
- **High availability**: replicas + Sentinel (automatic failover) or **Redis Cluster** (sharding across 16,384 hash slots; multi-key ops need the same slot: use hash tags `{user42}:a`). Managed: ElastiCache/MemoryDB, Azure Cache, Memorystore, Upstash.
- **Latency killers**: `KEYS *`, huge values (MBs), big collections with O(N) commands (`HGETALL` on millions), Lua scripts doing too much, swapping.
- **Security**: never expose 6379 to the Internet; `requirepass`/ACL users; TLS; bind to private networks; disable dangerous commands (`FLUSHALL`, `CONFIG`) for app users.
- **Monitoring**: `INFO stats` (hits/misses), `INFO memory`, `SLOWLOG GET`, latency, evicted keys, connected clients, keyspace sizes.

## 6. MongoDB and document stores

```javascript
db.conversations.insertOne({
  _id: "c_123", tenant: "acme", user_id: "u_9", title: "Refunds",
  messages: [{role: "user", content: "Can I get a refund?", ts: ISODate()}],
  tags: ["billing"], created_at: ISODate()
})
db.conversations.find({tenant: "acme", tags: "billing"}).sort({created_at: -1}).limit(20)
db.conversations.updateOne({_id: "c_123"}, {$push: {messages: {role: "assistant", content: "Yes, within 30 days."}}})
db.conversations.createIndex({tenant: 1, created_at: -1})
db.conversations.aggregate([
  {$match: {tenant: "acme"}}, {$unwind: "$messages"},
  {$group: {_id: "$messages.role", n: {$sum: 1}}}
])
```
- Flexible schema (use **JSON Schema validation** anyway), rich queries on nested fields, secondary indexes, aggregation pipeline, change streams, multi-document transactions (replica sets), horizontal sharding, Atlas Vector Search.
- Pitfalls: unbounded arrays (16 MB document limit; message histories should become separate documents after a size), missing indexes (collection scans), schema drift, multi-document invariants.
- Postgres `JSONB` covers many "document" needs with SQL and transactions; choose MongoDB when the team/ecosystem fits and the data is truly document-shaped at scale.
- Python: `pymongo` (sync), `motor` / async `pymongo` (async), `beanie`/`odmantic` (pydantic ODMs).

## 7. Other stores (know when and why)

- **DynamoDB**: serverless key-value/document; design with partition key + sort key and access patterns (single-table design); GSIs for alternate queries; pay per request; strong limits on query flexibility.
- **Cassandra/ScyllaDB**: write-optimised LSM storage, tunable consistency, query-driven tables (one table per query), no joins.
- **Elasticsearch/OpenSearch**: inverted index, analyzers (tokenisation, stemming, synonyms), BM25, aggregations, kNN/vector fields, hybrid queries; great for keyword retrieval in RAG and for logs; eventually consistent near-real-time (refresh interval).
- **Neo4j**: Cypher queries (`MATCH (a:Person)-[:WORKS_AT]->(c:Company) RETURN c`), used for knowledge graphs/GraphRAG (entities and relations extracted by LLMs).
- **Vector databases**: covered in track 04 (Qdrant, Milvus, Weaviate, Pinecone).
- **Embedded KV**: RocksDB, LMDB, SQLite (often the right answer for local tools).

## 8. Caching fundamentals

```mermaid
flowchart LR
    C[Client] --> B[Browser / CDN cache]
    B --> G[API gateway cache]
    G --> A[App in-process cache<br/>lru_cache, cachetools]
    A --> R[Shared cache<br/>Redis]
    R --> DB[(Source of truth)]
```
| Pattern | How | Trade-off |
|---|---|---|
| Cache-aside | app reads cache, on miss loads DB and fills cache | simple; first request slow; stale until TTL/invalidation |
| Read-through | cache library loads on miss | cleaner code, same staleness |
| Write-through | write cache and DB together | fresh reads; slower writes |
| Write-behind | write cache, flush DB later | fast writes; risk of loss |
| Refresh-ahead | refresh popular keys before expiry | avoids misses; extra load |

Key concerns:
- **Cache key design**: everything that changes the answer must be in the key (user/tenant, parameters, model version, prompt version, index version). Hash long inputs (`sha256` of canonical JSON).
- **TTL** bounds staleness; add **jitter** to TTLs so many keys don't expire at once.
- **Invalidation**: delete on write, versioned namespaces (bump `v2` -> `v3`), event-driven invalidation (pub/sub/CDC). "There are only two hard things: cache invalidation and naming things."
- **Stampede / dogpile**: many concurrent misses for the same hot key all hit the backend. Fixes: single-flight (lock or in-process future per key), stale-while-revalidate, probabilistic early refresh, request coalescing.
- **Negative caching**: cache "not found" briefly to protect the DB from repeated misses (and from enumeration attacks).
- **Penetration/avalanche**: random keys bypassing cache (use negative caching/Bloom filters); mass expiry (jitter, warm-up).
- **Size and eviction**: LRU/LFU, max entry size, compress large values.
- **Consistency**: caches serve possibly stale data; decide per use case how stale is acceptable.
- **Metrics**: hit rate, latency saved, evictions, memory, staleness incidents.
- **Security**: never let one tenant's cached answer leak to another (tenant in key), don't cache responses containing secrets/PII unless allowed, encrypt if required.

## 9. Caching for LLM and RAG systems

LLM calls are slow (seconds) and costly (per token): caching often gives the biggest cost win.

| Layer | What to cache | Key | Notes |
|---|---|---|---|
| **Exact response cache** | final completion | hash(model, params, system prompt version, messages, tool schema) | only safe for deterministic settings (temperature 0) or when reuse is acceptable |
| **Semantic cache** | answer for a *similar* question | embedding of normalised query; hit if cosine >= threshold | needs a high threshold (e.g. 0.95+), tenant/ACL scoping, evaluation of false hits |
| **Embedding cache** | vector for a text chunk/query | hash(embedding model + text) | huge savings on re-ingestion; deterministic |
| **Retrieval cache** | top-k chunk ids for a query | hash(query, filters, index version) | invalidate when the index changes |
| **Provider prompt caching** | repeated prompt prefixes | handled by the provider | put stable content (system prompt, documents) first |
| **Tool/API results** | external API responses | request params | respect upstream TTLs |

```mermaid
flowchart TD
    Q[User question] --> N[normalise + build key<br/>tenant, model, prompt version]
    N --> E{exact cache hit?}
    E -->|yes| OUT[return cached answer]
    E -->|no| S{semantic cache hit?<br/>cosine >= threshold within tenant}
    S -->|yes| OUT
    S -->|no| L[single-flight lock per key]
    L --> RAG[retrieve + LLM call<br/>rate limited]
    RAG --> W[store exact + semantic entries with TTL]
    W --> OUT
```
- Version everything in the key (model, prompt, retriever/index): when you change any, old entries must not be served.
- Personalised or permission-dependent answers must include user/role/ACL scope in the key.
- Track **cache hit rate** and **cost saved** as first-class metrics.
- Rate-limit LLM usage per user/tenant in **requests** and **tokens per minute**; budgets per day.
- Streaming responses: cache the assembled final text after the stream completes.

## 10. Python clients and testing

```python
import redis, json
r = redis.Redis.from_url("redis://localhost:6379/0", decode_responses=True, socket_timeout=1)
r.set("k", json.dumps({"a": 1}), ex=60)
pipe = r.pipeline(); pipe.incr("c"); pipe.expire("c", 60); pipe.execute()      # one round trip
import redis.asyncio as aredis                                                  # async client
```
- Connection pools are built in; set timeouts; handle `redis.ConnectionError` by **degrading gracefully** (treat cache as optional: on failure, go to the source).
- Serialisation: JSON (portable), msgpack (compact); never unpickle untrusted data.
- Tests: `fakeredis` (in-memory Redis implementation) for unit tests; real Redis in CI via Docker for integration tests.
- Libraries: `redis-py`, `cachetools`, `aiocache`, `diskcache` (local persistent cache), `limits`/`slowapi` (rate limiting for FastAPI), GPTCache-style semantic caches, LangChain/LiteLLM built-in caches.

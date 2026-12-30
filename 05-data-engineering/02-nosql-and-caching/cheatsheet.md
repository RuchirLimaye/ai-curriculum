# 02 - NoSQL and Caching: Cheatsheet

## Choosing a store
| Need | Use |
|---|---|
| system of record, transactions, joins | Postgres |
| sub-ms key lookups, TTL, counters | Redis / Valkey |
| flexible nested documents | MongoDB or Postgres JSONB |
| massive writes, known query shapes | Cassandra / DynamoDB |
| full-text relevance, logs | OpenSearch / Elasticsearch |
| relationships, multi-hop | Neo4j |
| embeddings | pgvector / Qdrant |

## Redis commands
```
SET k v EX 60 NX        GET k        DEL k / UNLINK k      EXISTS k     TTL k     EXPIRE k 60
INCR k   INCRBY k 5     MGET a b     GETDEL k
HSET h f v  HGET h f  HGETALL h  HINCRBY h f 1  HDEL h f
LPUSH q x   RPUSH q x  LPOP q  BRPOP q 5  LRANGE l 0 -1  LTRIM l -50 -1  LLEN l
SADD s x  SISMEMBER s x  SMEMBERS s  SCARD s  SINTER a b
ZADD z 10 m  ZINCRBY z 1 m  ZRANGE z 0 -1 WITHSCORES  ZREVRANGE z 0 9  ZRANGEBYSCORE z min max  ZREMRANGEBYSCORE z -inf t  ZCARD z
XADD s * f v  XGROUP CREATE s g $ MKSTREAM  XREADGROUP GROUP g c COUNT 10 STREAMS s >  XACK s g id
PUBLISH ch msg  SUBSCRIBE ch
SCAN 0 MATCH app:* COUNT 100   (never KEYS * in prod)
MULTI ... EXEC   WATCH k   EVAL "lua" 1 key arg
INFO stats  INFO memory  SLOWLOG GET 10  CONFIG GET maxmemory-policy
```

## Patterns
| Pattern | Recipe |
|---|---|
| cache-aside | `get` -> miss -> load source -> `set ex=ttl` |
| idempotency key | `SET idem:<key> 1 NX EX 86400` (false -> duplicate) |
| lock | `SET lock:<r> <token> NX PX 30000`; release with Lua compare-and-delete |
| fixed-window limit | `INCR rl:<id>:<window>`; `EXPIRE` on first increment |
| sliding-window limit | `ZREMRANGEBYSCORE` old; `ZCARD`; `ZADD now`; `EXPIRE` |
| token bucket | hash `{tokens, ts}`, refill by elapsed time, atomic via Lua |
| recent N items | `LPUSH` + `LTRIM 0 N-1` |
| leaderboard | `ZINCRBY` + `ZREVRANGE WITHSCORES` |
| reliable queue | Streams + consumer groups + `XACK` |
| invalidate namespace | bump version in key prefix |

## Eviction policies
`noeviction` (queues/data) | `allkeys-lru` / `allkeys-lfu` (pure cache) | `volatile-lru` / `volatile-ttl` (evict only keys with TTL)

## Cache design checklist
1. Key includes every input that changes the output (+ tenant, + versions).
2. TTL with jitter; explicit invalidation on writes.
3. Stampede protection (single-flight / stale-while-revalidate).
4. Negative caching for "not found".
5. Degrade gracefully if cache is down.
6. Measure hit rate, latency, cost saved, evictions.
7. No cross-tenant leakage; no secrets cached.

## LLM caching keys
```
exact:     sha256(json.dumps({"model", "params", "prompt_version", "messages"}, sort_keys=True))
embedding: sha256(embedding_model + "\0" + text)
retrieval: sha256(query_norm + filters + index_version)
semantic:  tenant-scoped vector index; hit if cosine >= 0.95 (tune on labelled pairs)
```

## MongoDB
```js
db.c.insertOne({...})  db.c.find({a: 1, "b.c": {$gt: 5}}).sort({ts: -1}).limit(10)
db.c.updateOne({_id}, {$set: {...}, $push: {arr: x}, $inc: {n: 1}})
db.c.createIndex({tenant: 1, ts: -1})   db.c.aggregate([{$match}, {$group}, {$sort}])
```

## Python
```python
r = redis.Redis.from_url(URL, decode_responses=True, socket_timeout=1)
r.set(k, v, ex=60, nx=True); r.get(k); p = r.pipeline(); ...; p.execute()
import fakeredis; r = fakeredis.FakeRedis(decode_responses=True)   # tests
```

## CAP / consistency
Partition -> choose consistency or availability. Eventual consistency = replicas converge later. Read-your-writes matters for UX (user edits then reloads).

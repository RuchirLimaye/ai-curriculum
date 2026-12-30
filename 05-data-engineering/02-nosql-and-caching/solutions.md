# 02 - NoSQL and Caching: Solutions

Parts B and C are implemented and asserted in [solutions_code.py](solutions_code.py) (runs on `fakeredis`; set `REDIS_URL` to use a real server).

## Part A
1. Key-value: Redis, caching LLM responses. Document: MongoDB, chat histories. Wide-column: Cassandra, high-volume event logs. Search: OpenSearch, BM25 keyword retrieval. (Also graph: Neo4j for knowledge graphs; vector: Qdrant for embeddings.)
2. Postgres gives transactions, constraints, joins and ad-hoc queries; each additional store adds operations, consistency problems (dual writes) and failure modes. Add one only when a measured access pattern needs it.
3. CAP: during a network partition a distributed store must choose between consistency and availability. PACELC: and when there is no partition, it trades latency against consistency.
4. Replicas converge eventually, so a read right after a write may return old data. Example: a user saves a setting, reloads and sees the old value. Mitigate with read-your-writes (read from primary after a write, session consistency, sticky routing) or updating the UI optimistically.
5. NoSQL stores have limited joins and secondary-query flexibility; efficient queries require data laid out by key for each access pattern (often duplicated).
6. High cardinality, even load distribution, present in the most common query filters, and stable over time (e.g. `tenant_id#user_id`, not `country` or `date` alone).
7. Commands execute one at a time on a single thread, so `INCR` cannot interleave with another increment; no lost updates without explicit locks.
8. `KEYS` walks the entire keyspace in one blocking command, stalling all clients on large databases. Use incremental `SCAN` with `MATCH`/`COUNT`.
9. RDB: periodic point-in-time snapshots, compact, faster restarts, may lose minutes of writes. AOF: logs every write, more durable (`everysec`), larger files, rewrite compaction. Often both.
10. Pure cache: `allkeys-lru` or `allkeys-lfu`. Job queue/data: `noeviction` (and enough memory), so jobs are never silently dropped.
11. Cache-aside: app loads on miss and fills the cache (simple; stale until TTL/invalidation; first request slow). Write-through: writes go to cache and DB together (fresh reads, slower writes, caches data that might never be read).
12. Many concurrent requests miss a hot key at once (e.g. after expiry) and all hit the backend. Prevent with single-flight/locking per key, stale-while-revalidate, early probabilistic refresh, TTL jitter, pre-warming.
13. Caching a "not found"/empty result for a short time so repeated lookups for missing keys don't hit the database (protects against bugs, scrapers and enumeration).
14. Keys created together (deploy warm-up, batch job) would expire together, causing a miss spike (avalanche); jitter spreads expiries.
15. Model name and version, decoding parameters (temperature, max tokens, top-p, tools/response format), system prompt/template version, full normalised message history, retrieval/index version for RAG, tenant/user/role scope when answers are personalised or permission-dependent.
16. Similar-looking questions can need different answers (negation, numbers, entities, permissions). Reduce risk: high threshold tuned on labelled pairs, tenant/ACL scoping, exclude queries with numbers/entities or user-specific context, short TTLs, monitor false-hit rate with feedback, allow bypass.
17. Fixed window: counter per time window; simple; allows bursts of 2x at boundaries. Sliding window: counts events in the last N seconds; accurate; more memory. Token bucket: tokens refill at a rate up to a capacity; allows controlled bursts and a smooth average rate.
18. With `BRPOP` a job leaves the list when taken; if the worker crashes, the job is lost. Streams keep messages pending until `XACK`, support consumer groups, retries/claiming (`XAUTOCLAIM`) and history.
19. Embed data that is read together, owned by the parent and bounded (address in user, a few attachments). Reference data that is shared, large, unbounded or updated independently (thousands of messages, product catalogue).
20. Treat the cache as optional: use short timeouts, catch connection errors, fall through to the source of truth (possibly with stricter rate limits/circuit breaker), emit metrics/alerts; never fail requests just because the cache is down (unless the store is a required dependency such as rate limiting, where you choose fail-open or fail-closed deliberately).

## Part B (redis-cli equivalents)
```
SET greeting hello EX 10 ; TTL greeting
INCR views:docs ; ZINCRBY views:leaderboard 1 docs ; ZREVRANGE views:leaderboard 0 2 WITHSCORES
HSET user:1 name Ada credits 10 ; HINCRBY user:1 credits 5 ; HGETALL user:1
RPUSH chat:c1 msg ; LTRIM chat:c1 -5 -1 ; LRANGE chat:c1 0 -1
SET idem:payment-123 1 NX EX 86400          (second call returns (nil))
INCR rl:fw:u1:<window> ; EXPIRE rl:fw:u1:<window> 10
ZREMRANGEBYSCORE rl:sw:u2 -inf <now-10> ; ZCARD rl:sw:u2 ; ZADD rl:sw:u2 <now> <unique-member>
MULTI ; DECRBY points:a 10 ; INCRBY points:b 10 ; EXEC
XGROUP CREATE events workers 0 MKSTREAM ; XADD events * type ingest ; XREADGROUP GROUP workers w1 COUNT 10 STREAMS events > ; XPENDING events workers ; XACK events workers <id>
SCAN 0 MATCH views:* COUNT 100
```
Note B7: the sliding-window check-then-add is not atomic across clients; production code wraps it in a Lua script (or `MULTI` with `WATCH`) so two concurrent requests cannot both pass at the limit.

## Part C
See the code: `cache_aside` (JSON + ±10% jitter), `make_llm_key` (normalised whitespace, `sort_keys=True`, version in payload), `TokenBucket` (injected clock), `SingleFlight` (20 threads, loader called once), `bump_version` (namespace invalidation).

## Part D
1. (a) `chat:{tenant}:{conv}` List of JSON messages, `LTRIM` to last N, `EXPIRE` 24h on each write; or a Hash for metadata + List for messages. (b) `tpm:{tenant}:{minute}` String counter, `INCRBY tokens`, `EXPIRE 120`; check before the LLM call with an estimate, reconcile after with actual usage; or a token bucket hash `tb:{tenant}` updated by Lua. (c) `emb:{model}:{sha256(text)}` String/bytes (float32 array or JSON), long TTL (e.g. 30 days) or none, LFU eviction. (d) `ret:{index_version}:{sha256(query+filters)}` List/JSON of chunk ids, TTL 1h; `index_version` read from `ret:index_version`, bumped when the index is rebuilt.
2. The similarity threshold was too low and the cache did not consider key entities: "annual" vs "monthly" are near-identical embeddings. Fix: raise the threshold, require entity/number match (extract slots), exclude such intents from semantic caching, verify candidates with a cheap reranker or LLM check, scope by product/plan, collect feedback to measure false hits.
3. Cache key changed (new prompt/model/version string, added a timestamp or request id to the key, non-deterministic JSON ordering), TTL shortened, namespace version bumped, Redis restarted/flushed or evicting heavily (memory limit), serialisation change (old entries unreadable), traffic mix changed, a bug bypassing the cache (feature flag), different Redis database/URL in the new environment.
4. `conversations {_id, tenant, user_id, title, created_at, last_message_at, message_count, last_messages: [up to 20 recent, embedded for fast UI]}` plus `messages {_id, conversation_id, tenant, seq, role, content, tokens, created_at}` with index `{conversation_id: 1, seq: 1}`. Avoids the 16 MB document limit and unbounded array growth while keeping the common read (recent messages) to one document.

## Part E
1. `SET key value NX EX seconds`
2. Sorted set (`ZINCRBY`, `ZREVRANGE`)
3. 6379
4. 16,384
5. `fakeredis`

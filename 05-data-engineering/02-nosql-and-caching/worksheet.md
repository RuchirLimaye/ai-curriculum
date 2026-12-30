# 02 - NoSQL and Caching: Worksheet

Use Docker Redis (`docker run -d -p 127.0.0.1:6379:6379 redis:7`) with `redis-cli`, or `fakeredis` in Python. Reference code: `solutions_code.py` (runs on `fakeredis`).

## Part A: Concepts
1. Name four NoSQL families with one example store and one use case each.
2. Why start with Postgres and add NoSQL stores only for specific access patterns?
3. Explain CAP in one sentence and PACELC in one more.
4. What is eventual consistency? Give a UX problem it can cause and a mitigation.
5. Why must you design NoSQL keys/documents around queries?
6. What makes a good partition key?
7. Why is each Redis command atomic, and why does that matter for counters?
8. Why is `KEYS *` dangerous in production? What do you use instead?
9. RDB vs AOF persistence.
10. Which eviction policy for a pure cache, and which for a job queue?
11. Cache-aside vs write-through.
12. What is a cache stampede and two ways to prevent it?
13. What is negative caching and why is it useful?
14. Why add jitter to TTLs?
15. What must be included in an LLM response cache key? Give five components.
16. Why is a semantic cache risky, and how do you reduce the risk?
17. Fixed window vs sliding window vs token bucket rate limiting.
18. Why are Redis Lists weaker than Streams for job queues?
19. When would you embed vs reference in MongoDB?
20. How should an app behave when Redis is unavailable?

## Part B: Redis hands-on (redis-cli or redis-py)
1. Set `greeting` to "hello" with a 10 s TTL; watch `TTL` count down; confirm it disappears.
2. Implement a page-view counter `views:<page>` with `INCR`; get the top 3 pages with a sorted set.
3. Store a user as a hash; increment a field; fetch all fields.
4. Keep the last 5 chat messages for a conversation with `RPUSH` + `LTRIM`.
5. Use `SET ... NX` to implement an idempotency check: the first call returns OK, the second returns nil.
6. Implement a fixed-window limiter allowing 3 requests per 10 s for a user; show the 4th is rejected.
7. Implement a sliding-window limiter with a sorted set.
8. Use `MULTI/EXEC` to transfer 10 points between two counters atomically.
9. Create a stream `events`, a consumer group, read with `XREADGROUP`, acknowledge with `XACK`, and inspect `XPENDING` before acking.
10. Use `SCAN` with `MATCH` to list keys with a prefix.

## Part C: Python coding
1. Write `cache_aside(r, key, loader, ttl)` returning `(value, hit: bool)` with JSON serialisation and TTL jitter of ±10%.
2. Write `make_llm_key(model, messages, params, prompt_version)` that is stable regardless of dict key order and whitespace in messages.
3. Write `TokenBucket(capacity, refill_per_sec, clock)` in pure Python; test bursts and refill with a fake clock.
4. Write a single-flight helper so 20 concurrent threads requesting the same missing key call the loader once.
5. Write a namespace invalidation helper: `bump_version(r, "rag:cache")` so all old keys stop being used.

## Part D: Design
1. Design the Redis keys, data types and TTLs for: (a) chat session memory, (b) per-tenant tokens-per-minute limits, (c) embedding cache, (d) retrieval cache that must invalidate when the index is rebuilt.
2. A semantic cache returned a wrong answer to "Can I cancel my *annual* plan?" using a cached answer for "Can I cancel my *monthly* plan?". What went wrong and how do you fix it?
3. Your cache hit rate dropped from 60% to 5% after a deploy. List likely causes.
4. Design MongoDB documents for conversations with possibly thousands of messages.

## Part E: Quick quiz
1. Command to set a key only if absent, with expiry?
2. Which data type implements a leaderboard?
3. Default Redis port?
4. Redis Cluster hash slots count?
5. Library to fake Redis in Python tests?

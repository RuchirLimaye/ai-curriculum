# DMP2 - llmcache: Exact + Semantic Caching and Rate Limiting for LLM Calls

**Module:** 02-data / 02 NoSQL and caching | **Needs:** Python 3.10+; `redis`, `fakeredis`, `pytest` for the Redis backend and tests; optional Redis server

## Goal
Cut LLM cost and latency safely: a caching layer with canonical keys, pluggable backends (in-process LRU and Redis), a tenant-scoped semantic cache, single-flight protection against stampedes, and rate limiting (in-process token bucket and a Redis sliding window shared across processes). The same patterns apply to embedding caches and retrieval caches in RAG.

## Files
| File | Purpose |
|---|---|
| `llmcache.py` | `canonical_key`, `MemoryBackend`, `RedisBackend`, `SemanticCache`, `TokenBucketLimiter`, `RedisSlidingWindowLimiter`, `CachedLLM` |
| `demo.py` | fake LLM (300 ms) + toy embedder; shows exact, semantic and miss latencies |
| `tests/test_llmcache.py` | 13 tests (keys, TTL/LRU, Redis via fakeredis, degrade-on-failure, scoping, versioning, semantic rules, single-flight with 10 threads, both limiters) |

## Run
```bash
cd mini-project
pip install redis fakeredis pytest
python demo.py
pytest
docker run -d -p 127.0.0.1:6379:6379 redis:7 && REDIS_URL=redis://localhost:6379/0 python demo.py   # optional
```
Demo output (first call pays the 300 ms LLM latency; repeats are sub-millisecond):
```
  300.8 ms  'What is the refund policy?'   -> ... (miss, LLM call)
    0.2 ms  'What is the refund policy?'   -> ... (exact hit)
    0.5 ms  'what is the   refund policy'  -> ... (semantic hit)
    0.3 ms  'Refund policy: what is it?'   -> ... (semantic hit)
exact=2 semantic=2 misses=2 llm_calls=2 hit_rate=67%
```

## How it works

```mermaid
flowchart TD
    REQ[complete tenant, messages, params] --> C{temperature == 0?}
    C -->|no| SF
    C -->|yes| K[canonical key: tenant, model, prompt version,<br/>normalised messages, params -> sha256]
    K --> E{backend.get key}
    E -->|hit| R1[return: exact hit]
    E -->|miss| S{single-turn and semantic cache?}
    S -->|similar >= threshold in scope| R2[return: semantic hit]
    S -->|no| SF[single-flight: first caller computes,<br/>others wait then re-read cache]
    SF --> RL[rate limiter acquire tenant<br/>429 -> RateLimitExceeded retry_after]
    RL --> LLM[call LLM]
    LLM --> W[store exact entry with TTL<br/>+ semantic entry]
    W --> OUT[return]
```

### Key design
`canonical_key` hashes a JSON payload with `sort_keys=True` and whitespace-normalised strings, so `{"a":1,"b":2}` and `{"b":2,"a":1}` give the same key. Everything that changes the answer is part of the key: **tenant**, model, **prompt version**, messages, parameters. Changing the prompt version automatically stops old entries from being served (`test_prompt_version_change_invalidates`).

### What is cached, and what is not
- Only deterministic requests (`temperature == 0`) are reused; sampled outputs are meant to vary.
- Semantic reuse only for **single-turn** questions: in a conversation, earlier turns change the meaning of the last question (`test_semantic_hits_only_for_single_turn_deterministic_requests`).
- Semantic scope = `tenant:model:prompt_version`, so one tenant can never receive another tenant's answer.

### Backends
- `MemoryBackend`: `OrderedDict` as an LRU (move to end on access, pop from front when full) + expiry timestamps from an injectable clock (tests advance time instead of sleeping). Thread-safe with a lock.
- `RedisBackend`: `SET key value PX ttl`; any exception becomes a cache miss and increments `errors`: **a cache outage must not break requests** (`test_redis_backend_degrades_to_miss_when_down`).

### Semantic cache
Embeds the question, compares cosine similarity with stored questions in the same scope, returns the best entry if similarity >= threshold. The brute-force scan is O(n) per lookup; with many entries, store vectors in a vector index (Redis vector search, Qdrant, pgvector). The toy hashed bag-of-words embedder in `demo.py` keeps everything offline; replace it with a real model (`sentence-transformers`) and **tune the threshold on labelled pairs of same/different questions**: it controls the false-hit rate.

### Single-flight (stampede protection)
A dict of `threading.Event` per key: the first caller (leader) computes; concurrent callers wait, then read the cache. Ten threads asking the same uncached question cause exactly one LLM call (`test_concurrent_identical_requests_call_llm_once`). Across multiple processes you would use a Redis lock (`SET lock:key token NX PX`).

### Rate limiting
- `TokenBucketLimiter`: per-key `(tokens, last_ts)`; tokens refill at `rate`/s up to `capacity` (burst). Raises `RateLimitExceeded(retry_after_s)`, which maps directly to HTTP 429 + `Retry-After`.
- `RedisSlidingWindowLimiter`: sorted set of event timestamps per key; remove old ones, count, add, all inside `WATCH`/`MULTI` with retry on `WatchError`, so concurrent processes cannot both pass at the limit. Two limiter instances sharing one Redis behave as one limit (`test_redis_sliding_window_limiter_shared_state`).
- The limiter is applied **only on cache misses**: cached answers are free (`test_rate_limit_applies_only_on_cache_miss`).

## Tasks
Core:
1. Run the demo with both backends; inspect Redis keys with `redis-cli --scan --pattern 'llm:*'` and `PTTL`.
2. Add an **embedding cache** (`EmbeddingCache.get_or_compute(model, texts)`) storing float32 bytes (`array('f').tobytes()`) in Redis; batch misses into one embedding call.
3. Add metrics: hit rate per tenant and **estimated cost saved** (tokens x price per token) and print them in the demo.
4. Add TTL jitter (±10%) to `CachedLLM` writes and a test using a fake clock.

Extensions (pick 2):
- **Token-based limits**: limit tokens per minute instead of requests (estimate tokens with `len(text)/4` or `tiktoken`).
- **Lua token bucket in Redis**: one atomic `EVAL` script; compare with the WATCH/MULTI approach under contention.
- **Distributed single-flight** with `SET NX PX` and a polling wait.
- **Stale-while-revalidate**: serve an expired entry while refreshing in the background.
- **Real embeddings**: plug in `sentence-transformers`; build 30 labelled question pairs; choose the threshold that keeps false hits below 1%.
- **Streaming**: wrap a generator, cache the assembled text after completion.
- **FastAPI**: expose `POST /chat` that returns 429 with `Retry-After` when limited (track 06).

## Acceptance checklist
- [ ] 13 tests pass; your additions are tested
- [ ] You can list every component of the cache key and why it is there
- [ ] You can explain when semantic caching is unsafe
- [ ] You can explain single-flight and the stampede it prevents
- [ ] You can compare token bucket and sliding window and choose one for an API

## Troubleshooting
| Problem | Fix |
|---|---|
| Low hit rate | key contains something volatile (timestamps, request ids), temperature > 0, or prompt version changed |
| Wrong cached answers | key missing tenant/user/ACL/version; semantic threshold too low |
| Redis `MISCONF`/OOM errors | set `maxmemory` + `allkeys-lru` for cache-only instances |
| Tests hang | a thread waits on an event that is never set: check that exceptions still reach `finally` |

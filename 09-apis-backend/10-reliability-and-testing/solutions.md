# 08 - Reliability: Solutions

## A
1. Averages hide long-tail stalls that dominate user experience and fan-out completion time.
2. Fixed window can allow boundary bursts; token bucket allows configured burst while controlling sustained rate.
3. Scope by tenant+operation; same key/body replays, changed body conflicts; retention must cover client retry horizon.
4. 429 caller/tenant exceeded policy; 503 service temporarily saturated/unavailable. Include retry hints where safe.
5. Closed passes and counts failures; open fails fast during cooldown; half-open allows small probes. Count transport/timeouts/selected 5xx, not business 4xx.
6. Each layer retries, increasing load on an already failing dependency and consuming resources/deadlines; use one retry owner/budget, jitter and breaker.
7. Isolated pool/semaphore/queue per dependency or tenant; one slow LLM cannot exhaust DB/API slots.
8. SLO is internal target; SLA is contractual external commitment with consequences (often based on SLO/error budget).
9. Raw user/document IDs, arbitrary URLs, prompts, high-cardinality values and secrets.
10. Load is expected profile, stress finds limit, spike tests abrupt increase, soak finds leaks/long-term drift.
11. Tenant/ACL, corpus/index version, embedding/model version, query parameters, locale and authorization-sensitive filters.
12. Stops duplicate resource consumption and reduces downstream load; winner must be accepted safely.

## B
AP8 project implements deterministic in-process token bucket, idempotency replay/mismatch and an async circuit breaker. Extend to Redis atomicity and real Locust/k6 traffic before production.

## C
Set total deadline (e.g. 4s); parallel vector/BM25 under semaphore with ~800ms deadline, return partial lexical/vector results; rerank only bounded top-K with ~700ms budget; LLM call with remaining ~2s and token cap. Per-tenant token/request/concurrency quotas; provider rate limit handling honors Retry-After within deadline, no retry storm, circuit breaker and cached/stale or retrieval-only fallback. If expensive work exceeds interactive budget, enqueue job/return 202. Track per-stage p50/p95/p99, TTFT, 429, semaphore/pool wait, tokens/cost, partial/fallback rate and tenant saturation.

## D
1. 429.
2. No; limits multiply across pods.
3. Half-open.
4. p95/p99 depending product SLO; p99 captures rarer tail.

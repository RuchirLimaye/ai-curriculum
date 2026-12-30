# 08 - Reliability: Cheatsheet

## Protect dependencies
Timeout/deadline + semaphore/bulkhead + bounded retries (transient only) + jitter + circuit breaker + fallback. Never retry every layer.

## Rate limiting
Key by authenticated tenant/key (not untrusted IP alone); global + per-tenant + endpoint/token/bytes/concurrency. 429 + `Retry-After`; 503 means capacity unavailable. Distributed replicas need atomic shared limiter.

## Idempotency
Scope `(tenant, operation, key)`; persist request hash + response/job ID. Same key/body replays; changed body -> 409. Atomic DB unique constraint/Redis script; TTL and cleanup.

## Circuit breaker
Closed -> Open after failure threshold -> Half-open limited probes after cooldown -> Closed on success. Exclude business 4xx. Observe state and fallback.

## Load tests
Load / stress / spike / soak. Capture p50/p95/p99, RPS, errors/429, concurrency, queue age, pool wait, cost, TTFT. Ramp gradually in isolated environment; set abort limits.

## SLO
Define eligible request, success, latency threshold and time window. Track error budget. Observe RED + USE. Avoid raw IDs as metric labels.

## AI-specific
Bound tokens, candidates, fan-out, streams and spend; include tenant/model/version in cache keys; cancel disconnected generation; retry billable work only if idempotent.

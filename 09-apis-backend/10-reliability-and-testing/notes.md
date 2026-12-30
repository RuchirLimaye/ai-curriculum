# 08 - Reliability, Rate Limits and Load Testing: Notes

Goal: keep APIs predictable during overload and dependency failures. Protect tenant fairness, make writes replay-safe, fail fast, and test against explicit service-level objectives.

## 1. Reliability vocabulary
- **Availability**: fraction of time requests meet availability criteria.
- **Latency**: distribution (p50/p95/p99), not average alone.
- **SLO**: target over a window (e.g. 99.9% successful requests under 500 ms). **Error budget** is allowed failures.
- **Throughput**: completed requests/sec; **saturation**: resource utilization where latency/errors rise sharply.
- **Tail latency**: slowest fraction often dominates fan-out/user experience.

Define success codes and excluded traffic; use RED (rate/errors/duration) for services and USE (utilization/saturation/errors) for resources. Observe per-route, tenant, upstream and model without high-cardinality secrets/IDs.

## 2. Rate limits and quotas
Limit by authenticated principal/tenant/API key, endpoint, model, token budget, bytes and concurrent streams/jobs. Client IP is a fallback, not identity (NAT/proxy). Trust forwarded IP only from known proxy.

Algorithms:
- Fixed window: simple counter; boundary bursts.
- Sliding log: precise but memory-heavy.
- Sliding window counter: approximate lower memory.
- Token bucket: sustained rate + configured burst capacity; tokens refill over time.
- Leaky bucket: smooths output rate.

For distributed workers/API replicas, in-memory limits multiply per process; use Redis atomic script/central gateway. Configure global + per-tenant ceilings and reserved capacity. Return 429 with `Retry-After`/rate headers; distinguish 503 service saturation. Token quotas must account for requested and actual usage.

## 3. Idempotency for writes
Client sends `Idempotency-Key` on retryable POST. Scope key by tenant + route/operation; store request hash, status and response/job ID with expiration. Same key/same hash replays prior outcome; same key/different hash returns 409. Concurrent duplicate requests must be serialized atomically by DB unique constraint/Redis script. Do not cache transient 500 as final result unless contract explicitly says so. For async jobs, key resolves to same job ID.

## 4. Timeouts and deadlines
Set connect/read/write/pool and total request deadlines. Budget includes queue wait, DB, retries, model and serialization. Propagate deadline downstream; nested calls consume remaining time. Timeout returns stable gateway error; cancel upstream work. Keep client/server timeouts aligned and prevent proxy from silently retrying non-idempotent methods.

## 5. Circuit breaker
Protect a failing dependency from retry storms:
- **Closed**: requests flow; count consecutive failures or rolling failure rate.
- **Open**: fail fast for cooldown; return fallback/503.
- **Half-open**: limited probes; success closes, failure reopens.
Classify transient transport/5xx as failure; 4xx business errors are not circuit failures. Add per-dependency breaker, bounded concurrency and retry budget; breaker state must be observable. A process-local breaker is not shared across replicas.

## 6. Bulkheads and graceful degradation
Separate connection pools, semaphores, worker queues and budgets by dependency/tenant. Bulkheads stop one failing provider from consuming all capacity. Degrade intentionally: cached/stale response, smaller model, lexical retrieval, partial results or 503; never return fabricated success. Shed optional work first. Limit queue length and reject early.

## 7. Retries and hedged requests
Retries amplify load during outage; use only for safe/transient operations, with exponential backoff+jitter, cap, Retry-After, attempts and deadline. Avoid retries at every layer. Hedged request sends a duplicate to alternate replica after a latency threshold; cancel loser, and use only idempotent reads or deduplicated writes. Measure extra load.

## 8. Caching and conditional requests
Use cache only where authorization and freshness are understood. Cache key includes tenant/ACL/model/version/parameters; avoid cross-tenant leakage. `ETag`/`If-None-Match` for stable representations; `Cache-Control` directives. Invalidate or version on data mutation; don't cache personalized responses publicly.

## 9. Load and stress tests
- **Load**: expected production traffic, verify SLO.
- **Stress**: increase until saturation/failure; find capacity and recovery.
- **Spike**: sudden burst; test autoscale/queue.
- **Soak**: long duration; detect leaks/drift.
- **Capacity**: concurrency/rate vs latency, cost and errors.
Use realistic think time, auth, payload sizes, tenant skew, streaming duration and upstream latency. Avoid production destructive writes; isolate test environment and cap model spend.

Measure p50/p95/p99, throughput, error/timeout/429, active concurrency, queue age, DB pool wait, provider quota, memory/CPU, cost/request, time-to-first-token. Test ramp and steady-state; compare with baseline. A single laptop benchmark is not capacity proof.

## 10. Failure injection and recovery
Inject dependency timeout, 429/503, malformed response, Redis/DB outage, slow client, process restart, duplicate delivery, clock skew and DNS failure. Verify bounded retries, breaker opens, cleanup occurs, DLQ works and recovery returns to healthy state. Document runbooks and alert thresholds.

## 11. Error response and observability
Stable Problem Details; include request/trace ID and retry hints where safe. Do not leak upstream body/secrets. Propagate trace context but validate inbound headers. Structured metrics/logs; use histograms for latency. Keep cardinality under control: don't label metrics with raw user IDs, URLs or document IDs.

## 12. AI service reliability
Set per-tenant request and token budgets; request max output tokens; bound retrieval fan-out and rerank candidates; track provider quota/latency/cost; cache embeddings by model+text hash; use model fallback with explicit quality tracking. Avoid retrying billed non-idempotent generations unless provider supports idempotency. Stream disconnects should cancel generation; durable jobs checkpoint.

## 13. Checklist
- Per-route SLO and dependency budgets; explicit timeout/deadline.
- Rate/concurrency/queue bounds; fair tenant quotas.
- Idempotency for writes; retry/backoff; circuit breaker and bulkhead.
- Safe cache keys and invalidation; uniform error contract.
- Load/stress/soak and dependency failure tests; recovery and cost measured.
- Dashboards/alerts/runbooks; no sensitive/high-cardinality labels.

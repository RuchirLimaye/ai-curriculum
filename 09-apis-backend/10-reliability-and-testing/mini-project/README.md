# AP8 - Rate limits, idempotency and circuit breaker

## Goal
Implement testable reliability primitives: a token-bucket limiter, idempotent operation replay with request-hash conflict detection, and async circuit breaker with closed/open/half-open states.

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest -q
```

## How it works
- `TokenBucket` is a deterministic single-process primitive with injected monotonic clock. API uses it to return 429 and `Retry-After`.
- `IdempotencyStore` scopes keys to tenant+operation, stores canonical request hash and response; same request replays, changed request returns conflict.
- `CircuitBreaker` counts configured failures, fails fast while open, and admits a probe after cooldown.

## Tests
Test burst/refill, per-tenant limits, exact replay/mismatch, open/half-open transitions, fail-fast and successful recovery.

## Limitations
All state is process-local and resets on restart; multiple API replicas each get a separate quota and duplicate idempotency records. `X-Tenant` is deliberately a test-only stand-in and is caller-controlled; production must use AP5's verified principal for tenant identity. Replace with Redis atomic Lua/transaction or DB unique constraints for distributed deployments. In-flight concurrent requests need atomic reservation, not the simplified dictionary store. Breaker state is per process; use telemetry and carefully decide if shared coordination is required.

## Load testing
A Locust/k6 script should use synthetic tenant keys and realistic arrival rates; run only against isolated staging. Track p50/p95/p99, RPS, 429/5xx, memory, queue/pool wait, and stop at spend/safety limits. Do not load test public model endpoints without explicit quota approval.

Optional Locust script: install Locust separately, start the API, then run `locust -f load/locustfile.py --host http://127.0.0.1:8000` against the local demo. The script treats 429 as an expected throttling response; use only synthetic data and an isolated environment.

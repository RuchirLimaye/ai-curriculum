# AP3 - Bounded Async Fan-out

**Module:** 06 APIs / 03 Async APIs | **Needs:** Python 3.11+, httpx, pytest

## Goal
Implement reusable async primitives for downstream fan-out: bound concurrency, collect partial failures, retry transient transport errors with injected backoff, race for the first successful upstream and ensure losing tasks are cancelled/cleaned up.

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest -q
```

## Design
- `map_limited` uses an `asyncio.Semaphore`; `gather` preserves input ordering. It creates tasks for all inputs, so use chunking/queue for extremely large inputs.
- `map_partial` catches ordinary per-item exceptions and turns them into explicit success/failure records; cancellation is re-raised.
- `retry_async` accepts only explicitly retryable exception classes; callers must include status policy (429/5xx) and honor `Retry-After` in the HTTP layer.
- `first_success` races coroutine candidates; first successful result wins. Failed candidates do not stop the race; if all fail an `ExceptionGroup` is raised. Timeout cancels pending children.
- `fetch_many` accepts IDs, not arbitrary URLs, preventing the helper from becoming a server-side request forgery primitive. Supply an allowlisted `base_url` and auth policy when constructing the client.

## Test coverage
- peak active calls never exceeds the limit, ordered results
- failures become partial-result entries
- retry delays are deterministic through injected sleep and jitter
- first-success wins and cancels losers; all-fail and timeout
- HTTP helper only constructs paths from constrained IDs; mock transport avoids network

## Production caveats
- Apply one total deadline across the whole operation, not a fresh timeout for every stage.
- Per-process semaphore limits multiply across replicas; use provider-side quotas/distributed rate limiting when necessary.
- Add metrics for pool wait, semaphore wait, upstream latency/status, retries, cancellations and partial failure.
- Do not retry non-idempotent writes without an idempotency key.

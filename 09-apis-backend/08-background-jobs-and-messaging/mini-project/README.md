# AP7 - Durable document jobs with Redis Streams

## Goal
Return `202 Accepted` for ingestion requests, persist a job record and stream event, expose safe status, and process deliveries with explicit retry/dead-letter behavior. The API accepts a Redis-compatible client so tests run with `fakeredis` and require no server.

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest -q
```

## Components
- `app/jobs.py`: job state and Redis Stream enqueue/worker adapter.
- `app/main.py`: API factory, enqueue/status endpoints.
- `tests/test_jobs.py`: fake Redis integration tests.

## Contract
`POST /v1/ingestions` with document ID returns 202 plus job ID and status URL. `GET /v1/jobs/{id}` returns queued/running/succeeded/failed and safe failure code. Worker function `run_one` consumes one stream entry, records attempts, calls an injected async processor, then persists success and acknowledges. Transient/ordinary exceptions are retried up to the configured count; exhaustion marks failed and copies a compact event to `jobs:dead`.

## Delivery caveats
Redis Streams consumer groups are at-least-once. A crash after an external side effect but before acknowledgment can repeat it; processor must be idempotent using the job ID/stage key. This lab's worker does not yet reclaim stale pending messages or implement backoff/lease heartbeats; add `XAUTOCLAIM`, scheduled retry and an operator DLQ replay tool before production. API enqueue uses a transactional pipeline for job hash + stream append, but it does not implement request idempotency (AP8).

## Production integration
Use a protected Redis deployment, TLS/ACLs, durable persistence/retention, per-tenant quotas, verified AP5 principal, outbox if job creation also mutates a SQL DB, queue-age alerts, worker graceful shutdown, schema versioning, and integration tests against real Redis. Don't put document bytes, prompts or credentials in message fields.

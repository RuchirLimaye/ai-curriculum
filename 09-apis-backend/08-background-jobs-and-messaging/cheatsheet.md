# 07 - Background Jobs: Cheatsheet

## API
`POST` returns 202 + job id + `Location`/status URL. Poll status: queued/running/succeeded/failed/cancelled; progress and safe error code. Tenant-check status and cancel.

## Delivery
At-least-once => duplicate execution possible. Persist result before ack; idempotent side effects keyed by job/stage. Outbox for DB+broker dual-write. Reclaim stale pending work.

## Envelope
`job_id`, `schema_version`, `type`, `tenant_id`, actor, resource ID/version, request/trace ID, idempotency key. Pass opaque IDs, not document body/secrets.

## Retry
Transient only; `Retry-After`; exponential backoff+jitter; attempts + total deadline + budget. Permanent errors -> failed/DLQ. DLQ replay/void is audited.

## Operate
Bound global/per-tenant concurrency; backpressure producer; monitor oldest queue age, depth, duration, attempts, DLQ, spend. Graceful shutdown; client disconnect does not cancel durable job.

## Tests
202/status; tenant isolation; duplicate delivery; retry then success; poison->DLQ; crash/reclaim; graceful shutdown; schema version compatibility.

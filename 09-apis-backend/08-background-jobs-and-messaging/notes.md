# 07 - Background Jobs and Queues: Notes

Goal: move slow, failure-prone and durable work out of HTTP request lifetimes. Return a job resource, process asynchronously, expose state, retry safely and operate the queue.

## 1. When use a job
Use a background job when work can outlive client request: document parse/OCR/embed/index, batch exports, provider calls with long latency, scheduled cleanup. A 202 response means accepted for processing, not completed. Keep small, fast, bounded work synchronous when the caller needs immediate result.

## 2. Queue anatomy
Producer (API) validates + persists job -> broker stores message -> consumer claims -> handler executes -> state/result persisted -> ack. Components: broker (Redis Streams/RabbitMQ/SQS/Kafka), worker pool, job store/status API, retry policy, dead-letter queue, metrics and operator controls.

A broker message is a **delivery**, not a unique execution. At-least-once delivery means duplicates are possible. Exactly-once effects are generally not guaranteed across database/provider/broker boundaries; build idempotent handlers and idempotency keys.

## 3. HTTP job contract
`POST /v1/ingestions` returns `202 Accepted`, job ID, status URL and perhaps `Location`/`Retry-After`. `GET /v1/jobs/{id}` returns status (`queued`, `running`, `succeeded`, `failed`, `cancelled`), timestamps, progress and safe error code. Do not expose stack traces, provider response secrets or cross-tenant job existence. Cancel is best-effort and state-dependent. Webhook callbacks need signature verification and retry semantics.

## 4. Job envelope and identity
Include job ID, schema version, type, tenant ID, actor/key ID, resource ID, requested-at, trace/request ID, attempt and idempotency key. Avoid putting full document contents, prompts, credentials or large payloads in broker; store data and pass opaque ID/version. Validate envelope on worker and re-check tenant authorization/state.

## 5. Acknowledgment and delivery semantics
- **Ack after durable success**: if worker crashes before ack, broker redelivers (at-least-once).
- **Ack before work**: crash can lose work (at-most-once).
- Persist output/state before ack. A crash between output commit and ack causes duplicate; use idempotent upsert/unique job key.
- Visibility timeout/consumer pending list detects abandoned work; reclaim after worker lease expires. Heartbeat for long processing.
- Ensure job status and broker message are coordinated; transactional outbox avoids database+queue dual-write gap.

## 6. Idempotency and side effects
Define idempotency scope (tenant + operation + key), request hash, retention window and replay behavior. Same key + same request returns prior job/result; same key + different body -> 409. Worker side effects need their own idempotency (unique `(job_id, stage)` record, upsert, provider idempotency key). Design checkpointed stages so a retry resumes without duplicate billable calls when possible.

## 7. Retry and dead letters
Retry transient network/429/5xx/timeouts; don't retry invalid input, authorization or permanent parse errors. Exponential backoff + jitter, max attempts, total deadline and retry budget. Honor `Retry-After`. After max attempts, move to DLQ with reason code, original job ID and attempt history; restrict DLQ access and retention. Operators need inspect/replay/void controls with audit.

## 8. Ordering, concurrency and backpressure
- Choose per-tenant and global concurrency; consider DB connection pool/provider quota/GPU throughput.
- Bounded queues prevent memory overload; reject/throttle producers or return 429/503 with retry guidance when capacity is exhausted.
- Ordering is only guaranteed under specific broker/partition/group configuration; don't assume global order.
- Long jobs need progress checkpoints and heartbeat; avoid one worker blocked indefinitely.
- Separate CPU/OCR/model queues from lightweight I/O queues; scale by queue age/depth, not just CPU.

## 9. Worker shutdown and cancellation
Stop accepting new work, finish or safely release in-flight delivery, ack only committed work, close DB/broker clients, and use grace period. Job cancellation should be cooperative/checkpointed. A client disconnect does not cancel durable work. Do not kill worker mid-transaction without recovery strategy.

## 10. Celery, Redis Streams and cloud queues
- Celery provides task routing, retry, schedules and worker management; broker/result backend semantics still need configuration. Avoid serializing arbitrary Python objects; use JSON schema.
- Redis Streams provides consumer groups, pending entries, `XACK`, reclaim/claim and stream trimming; design retention and DLQ explicitly.
- SQS/RabbitMQ/Kafka have different visibility, ordering, retention and ack behavior. Abstract business handler from broker API; learn each broker's delivery contract.

## 11. Observability and SLOs
Track enqueue rate, queue depth/oldest age, dispatch lag, active workers, job duration by stage, retry/timeout/DLQ, success/failure, cancellation, provider spend and tenant saturation. Propagate trace/request/job IDs. Alert on queue age and DLQ growth. Logs must not contain credentials or full private documents/prompts.

## 12. Security
Authenticate and authorize enqueue; constrain job type/resource/tenant on worker; protect broker network/credentials; validate message schema; rate/quota per tenant; restrict admin replay; encrypt data and set retention. Queue messages are untrusted input even from internal producers.

## 13. Testing
Test API 202/status, duplicate/idempotency, tenant privacy, worker success/failure, transient retry, max-attempt DLQ, duplicate delivery, crash after side effect, abandoned-message reclaim, graceful shutdown, schema compatibility and backpressure. Unit tests use fake broker; integration tests use actual broker in CI/staging.

## 14. Common mistakes
- `BackgroundTasks` used for durable work (process restart loses task).
- Ack before durable result; output lost on crash.
- Retry every exception forever; poison messages loop.
- Assume exactly-once and duplicate side effects.
- Store raw document/prompt/key in broker payload.
- Expose worker exception/stack trace via status endpoint.
- Run all tenants with unlimited concurrency.
- No DLQ, no queue-age alert, no replay audit.

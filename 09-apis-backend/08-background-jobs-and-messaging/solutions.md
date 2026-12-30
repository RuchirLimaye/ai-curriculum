# 07 - Background Jobs: Solutions

## A
1. Server accepted responsibility for asynchronous processing; it does not promise work has started/succeeded.
2. At-most-once may lose work; at-least-once can redeliver; exactly-once external side effects are generally not attainable across independent systems. Implement idempotency.
3. Ack after success allows redelivery after crash; crash after effect but before ack can repeat work, so handler/effect must be idempotent.
4. Scope by tenant+operation+key, persist request hash and response/job ID; replay same hash, reject changed body with 409; define TTL.
5. Retry bounded transient transport/rate/temporary server errors; poison/permanent invalid messages fail repeatedly and should be DLQ'd, not loop forever.
6. Small validated envelope with IDs/version/tenant/trace; large content and secrets stay in protected DB/object storage.
7. Persist domain state and event in one DB transaction; relay publishes outbox later with retry/idempotent consumers.
8. Claim stale pending entry after lease timeout/heartbeat expiry and retry within max-attempt policy.
9. Durable work survives caller disconnect/restart; cancellation needs an explicit authorized state transition.
10. Queue age/depth, enqueue/dequeue rate, job latency, success/failure, retries/DLQ, active workers, provider spend.
11. Enforce principal tenant on enqueue/status/data, per-tenant concurrency/token quotas, broker ACL and resource fair scheduling.
12. Replay may repeat side effects or execute malicious/invalid payload; restrict permission and log actor, reason, job, time/result.

## B
AP7 project exercises the API/state contract and adapter seam; add real broker worker features from the worksheet. Production adapter must ack after durable state commit and reclaim pending deliveries.

## C
Write chunks with deterministic IDs `(tenant, document_id, document_version, chunk_index)` using upsert, not append. Store a processing version/checkpoint; only mark source version indexed after all chunks committed. On document replacement, delete prior version IDs or use versioned namespace + atomic alias/swap. Use provider idempotency if embeddings have billable side effects; duplicate work should not duplicate index rows.

## D
1. Never.
2. 202 Accepted.
3. Dead-letter queue.
4. At-least-once, with duplicate deliveries expected.

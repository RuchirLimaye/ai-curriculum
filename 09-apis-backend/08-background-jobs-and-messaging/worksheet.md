# 07 - Background Jobs: Worksheet

## A. Concepts
1. What promise does HTTP 202 make (and not make)?
2. Compare at-most-once, at-least-once and exactly-once effects.
3. Why ack only after durable success? What duplicate risk remains?
4. Design an idempotency key scope and payload mismatch policy.
5. Which failures retry, and what is a poison message?
6. What belongs in a broker envelope vs object storage/DB?
7. What is a transactional outbox?
8. How do you reclaim a worker-crash delivery?
9. Why don't client disconnects cancel durable jobs?
10. Name five queue SLO/metrics.
11. How isolate tenants and protect provider quotas?
12. Why audit DLQ replay?

## B. Coding
1. Add `POST /ingestions` returning 202/Location and `GET /jobs/{id}`.
2. Use a consumer group; process one message and ack only after DB commit.
3. Add a transient retry with backoff and permanent-failure DLQ after 3 attempts.
4. Make worker idempotent when same delivery arrives twice.
5. Add stale pending claim/recovery after simulated worker crash.
6. Add tenant quota/admission control and return 429/503 when saturated.
7. Add outbox table + relay; test crash between DB commit and publish.
8. Add cancellation request and checkpoint-aware worker behavior.

## C. Scenario
A document job writes chunks to a vector index, then crashes before ack. On retry it re-embeds and appends duplicate chunks. Design a safe stage key/upsert scheme and cleanup for re-ingestion.

## D. Quick quiz
1. Should a job payload include the raw API key?
2. What status represents accepted asynchronous work?
3. Where do poison messages go?
4. What is the common delivery guarantee for reliable broker queues?

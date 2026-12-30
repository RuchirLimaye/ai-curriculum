# 08 - Reliability: Worksheet

## A. Concepts
1. Why p99 vs average latency?
2. Compare token bucket with fixed window.
3. What determines idempotency key scope and payload mismatch policy?
4. 429 vs 503?
5. Explain circuit breaker states and what counts as failure.
6. How do retries cause a cascading failure?
7. What is a bulkhead? Give API/AI example.
8. How is an SLO different from an SLA?
9. Which labels should not be used in a metric?
10. Load vs stress vs spike vs soak test?
11. Which dimensions belong in an AI cache key?
12. Why cancel a hedged request loser?

## B. Coding
1. Implement a token bucket with injected clock; test refill, burst and invalid rates.
2. Add Redis atomic rate limit keyed by tenant+route and 429 `Retry-After`.
3. Implement idempotency store with request hash, TTL, replay and mismatch 409; test concurrent duplicate requests.
4. Implement circuit breaker with threshold/cooldown/half-open probe; use fake clock.
5. Add bounded retries that honor deadline/Retry-After and do not retry permanent 4xx.
6. Write Locust/k6 scenario for realistic authenticated tenant mix, ramp and steady state.
7. Define API SLO dashboard and alert for queue age, p99 and token spend.
8. Run fault injection (slow/429/503) and show fail-fast recovery.

## C. Design task
A RAG endpoint fans out to vector DB, BM25, reranker and LLM; p99 is 12s and provider returns 429 at peak. Propose budgets, limits, fallback, queueing, retry and telemetry.

## D. Quick quiz
1. Which response code for rate limit?
2. Does process-local token bucket enforce global limit across pods?
3. What breaker state permits limited test calls?
4. Which percentile usually informs tail-latency SLO?

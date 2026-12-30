# 03 - Async APIs: Solutions

## Part A
1. A coroutine object; it does not execute until awaited or scheduled as a task.
2. It runs each coroutine until it awaits; that task yields while I/O is pending, so the loop runs another ready task and resumes the first when its socket is ready.
3. It blocks the event-loop thread for a full second, stalling all concurrent requests/tasks on that loop.
4. FastAPI runs sync `def` handlers in a threadpool; async handlers run on the event loop, so all I/O must be non-blocking/awaited.
5. Reuses connections/TLS sessions, controls pool size and avoids one handshake per request.
6. A counter/semaphore permits at most N simultaneous holders. It protects sockets, DB pools and upstream quotas.
7. `gather` collects in input order and propagates an exception (unless `return_exceptions=True`); `TaskGroup` scopes tasks and cancels siblings when one fails, raising an exception group.
8. Pass the caller's absolute deadline or remaining budget downstream so nested calls cannot each consume the full timeout.
9. Cancellation is the mechanism for client disconnect/shutdown/timeouts. Swallowing it leaves orphan work and prevents graceful shutdown.
10. Retry transient timeout/connection errors, 429 (honouring Retry-After), 502/503/504; don't retry validation/auth/most 4xx. Writes require idempotency.
11. Random delay disperses retries from many clients so they do not all hit the provider at once (thundering herd).
12. Producer slows/blocks when downstream queue or service is full, bounding memory and protecting consumers.
13. A consumer called `get()` but failed/was cancelled before `task_done()`, or there are fewer sentinels than workers.
14. Process restart loses in-memory queue/state; no durable ack, visibility, retry or cross-process sharing. Use Redis Streams/RabbitMQ/Kafka/SQS/Celery.
15. Async overlaps I/O waits, but the GIL still limits CPU-bound Python bytecode; use process/native code for CPU.

## Part B
Runnable reference implementations for bounded concurrency, first-success cancellation and producer/consumer are in [solutions_code.py](solutions_code.py). Test with `python solutions_code.py` (all assertions pass).

## Part C
1. Both calls are wrong: `time.sleep` blocks the loop; `httpx.get` is the sync API and is not awaited. Use `await asyncio.sleep(2)` and a shared `httpx.AsyncClient` (`await client.get(...)`), with a timeout. Or define a sync route and use `requests`.
2. It returns a coroutine object, not fetched data; `result = await fetch()`.
3. Unbounded fan-out can create 100k simultaneous connections/tasks and exhaust memory/provider quota. Use `Semaphore`, batches, queue/back-pressure.
4. `except BaseException` swallows `CancelledError` (and KeyboardInterrupt/SystemExit). Do cleanup in `finally` or catch `CancelledError`, cleanup, and re-raise.

## Part D
1. `asyncio.Semaphore`.
2. `await asyncio.to_thread(func, *args)`.
3. `asyncio.timeout(seconds)`.
4. HTTPX has a default timeout (5s inactivity) but make explicit connect/read/write/pool and overall deadlines for your SLA.
5. 429.

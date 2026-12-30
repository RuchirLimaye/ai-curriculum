# 03 - Async APIs: Worksheet

## Part A: Concepts
1. What does `async def f()` return before it is awaited?
2. How does an event loop run multiple I/O tasks on one thread?
3. Why is `time.sleep(1)` in `async def` harmful?
4. FastAPI sync `def` vs `async def` route execution.
5. Why reuse an `httpx.AsyncClient`?
6. What is a semaphore; why use it for fan-out?
7. `gather` vs `TaskGroup`; what happens on child failure?
8. What is deadline propagation?
9. Why must cancellation be re-raised?
10. Which errors should an HTTP client retry? Which should not?
11. How does jitter help during provider outage?
12. What is back-pressure?
13. Why can a queue `join()` hang?
14. Why is in-process queue not suitable for durable jobs?
15. What is the GIL's relevance to async?

## Part B: Coding
1. `map_limited(fn, items, limit)` returning results in original order; prove peak concurrency <= limit.
2. `fetch_many(ids, client)` with per-request timeout and per-item partial failures.
3. Add retry with exponential backoff+jitter; inject sleep and test delays without sleeping.
4. Implement `first_success(coros, deadline)` which returns first successful result and cancels others; test all-fail and timeout.
5. Implement async producer/consumer with bounded queue and 3 workers; process exactly 100 items; shutdown with sentinels.
6. Propagate a total 5-second deadline through 3 downstream calls; each call gets only remaining time.
7. Test client cancellation: cancel a slow task and assert its `finally` cleanup runs.
8. Build an async FastAPI endpoint that fans out to 3 mocked catalog services; return partial results and per-source errors.

## Part C: Debug
```python
# 1
async def handler():
    time.sleep(2)
    return await httpx.get("https://api.test")
# 2
async def handler():
    result = fetch()  # no await
    return result
# 3
async def handle_many(ids):
    return await asyncio.gather(*(fetch(i) for i in ids))  # 100,000 IDs
# 4
async def worker():
    try: await asyncio.sleep(60)
    except BaseException: return None
```
Explain and fix each.

## Part D: Quick quiz
1. API for bounded task concurrency?
2. API to offload sync work to a thread?
3. Which timeout context manager is built into Python 3.11?
4. What is the default HTTPX async client timeout behaviour; should you rely on it?
5. HTTP code for provider rate limit?

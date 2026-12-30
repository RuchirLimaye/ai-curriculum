# 03 - Async APIs: Cheatsheet

## Choose
| Work | Tool |
|---|---|
| I/O + async-native library | `async def` + `await` |
| blocking I/O library | FastAPI `def` threadpool or `asyncio.to_thread` |
| CPU-bound Python | process pool / worker |
| GPU | dedicated model server + batching |

## HTTPX async client (create once in lifespan)
```python
limits = httpx.Limits(max_connections=100, max_keepalive_connections=20)
timeout = httpx.Timeout(connect=2, read=8, write=5, pool=2)
async with httpx.AsyncClient(limits=limits, timeout=timeout) as c:
    r = await c.get(url); r.raise_for_status(); data = r.json()
```

## Bound fan-out
```python
sem = asyncio.Semaphore(20)
async def one(x):
    async with sem: return await call(x)
results = await asyncio.gather(*(one(x) for x in xs))  # input order preserved
```
`asyncio.as_completed(tasks)` yields completion order. `TaskGroup` (3.11+) cancels siblings on failure.

## Timeouts / cancellation
```python
async with asyncio.timeout(10): result = await work()  # 3.11+
await asyncio.wait_for(work(), timeout=10)              # 3.10
try: ...
except asyncio.CancelledError:
    await cleanup()
    raise                       # never swallow cancellation
```

## Retry
Retry timeouts/transport/429/5xx only; respect Retry-After; idempotency for writes.
`delay = min(cap, base * 2**attempt) + random.random() * base`
Max attempts + overall deadline; retries amplify load -> use semaphore/circuit breaker.

## gather errors
```python
results = await asyncio.gather(*tasks, return_exceptions=True)
for r in results:
    if isinstance(r, Exception): ...  # do not silently ignore
```

## Queue
```python
q = asyncio.Queue(maxsize=100)
await q.put(item)          # back-pressure when full
item = await q.get()
try: await process(item)
finally: q.task_done()
await q.join()
```

## Test concurrency
Count active fake calls; increment/decrement under lock; await a small fake delay; assert `peak <= limit`. Inject sleep/clock/transport for deterministic tests.

## Never block event loop
No `time.sleep`, `requests`, sync DB calls, large CPU loops in `async def`. Use `await asyncio.sleep`, httpx async, thread/process executor or queue.

## Metrics
TTFT, p50/p95/p99, requests/s, active tasks, semaphore wait, pool wait, timeout/retry/429 count, queue depth, upstream latency/error rate.

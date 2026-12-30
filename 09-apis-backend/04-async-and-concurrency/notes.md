# 03 - Async Python for APIs: Notes

Goal: handle high-concurrency I/O correctly in an API: know when to use async, bound fan-out, set deadlines, retry only transient errors, preserve cancellation, and avoid blocking the event loop. This is directly useful for RAG (parallel retrieval/reranking/LLM calls), APIs and ingestion.

## Contents
1. Concurrency concepts and choosing a model
2. Event loop, coroutines, tasks
3. FastAPI sync vs async route execution
4. Async HTTP clients and connection pools
5. Bounded fan-out with semaphores
6. Timeouts, deadlines and cancellation
7. Retries, backoff, jitter and idempotency
8. Partial failure and structured concurrency
9. Back-pressure and queues
10. CPU work vs I/O work
11. Testing async code and measuring concurrency
12. Common async failure modes
13. Patterns for AI services

---

## 1. Concurrency concepts and choosing a model

- **Concurrency**: make progress on multiple tasks by interleaving; **parallelism**: execute simultaneously on multiple cores.
- **I/O-bound** tasks spend time waiting on network/disk/DB: use asyncio or threads.
- **CPU-bound Python** loops consume CPU: use processes or native/vectorised libraries (NumPy/PyTorch); async does not make CPU work faster.
- **GIL** in CPython restricts Python bytecode to one thread at a time (native libraries often release it).

| Workload | Suitable model |
|---|---|
| Many HTTP/DB calls with async libraries | `asyncio` |
| Blocking library / sync DB driver | threadpool (`def` FastAPI route or `asyncio.to_thread`) |
| CPU-heavy parsing/model preprocessing | process pool / separate worker |
| GPU inference | dedicated serving process + batching (vLLM/Triton), not one Python coroutine per GPU op |
| Durable, retryable task | queue + worker (AP7), not in-request background work |

## 2. Event loop, coroutines and tasks

```python
import asyncio

async def fetch_one(url: str) -> str:
    await asyncio.sleep(0.1)        # yields control while waiting
    return url

async def main():
    a = asyncio.create_task(fetch_one("a"))
    b = asyncio.create_task(fetch_one("b"))
    return await asyncio.gather(a, b)

asyncio.run(main())                 # creates/runs/closes the event loop
```
- `async def` creates a **coroutine function**; calling it returns a coroutine object (does not run it). `await` drives it until it completes or yields.
- **Task** schedules a coroutine on the loop. The loop switches to another task when the current one awaits I/O.
- Async is **cooperative**: any blocking call (`time.sleep`, `requests.get`, sync DB, CPU loop) freezes the whole loop.
- Python 3.11+: `asyncio.TaskGroup` is structured concurrency: tasks belong to a scope; a failure cancels siblings and reports an `ExceptionGroup`.

```mermaid
sequenceDiagram
    participant L as Event loop
    participant A as Task A: HTTP request
    participant B as Task B: DB query
    L->>A: run until await socket
    A-->>L: yield (network pending)
    L->>B: run until await DB
    B-->>L: yield (DB pending)
    Note over L: socket response ready
    L->>A: resume with response
    A-->>L: result
    Note over L: DB response ready
    L->>B: resume with rows
```

## 3. FastAPI sync vs async route execution

```python
@app.get("/sync")
def sync_route():
    return requests.get("https://upstream", timeout=3).json()  # FastAPI dispatches def to threadpool

@app.get("/async")
async def async_route(client: httpx.AsyncClient = Depends(get_client)):
    r = await client.get("https://upstream")                 # cooperative async I/O
    return r.json()
```
- Use `async def` when all I/O in the call path is async-native (httpx.AsyncClient, asyncpg, redis.asyncio).
- Use `def` when using blocking sync libraries; FastAPI runs it in a worker thread (bounded threadpool).
- Do not call `requests` in `async def`; do not wrap tiny async calls in `asyncio.run` per request.
- Async route still blocks if it calls sync file/PDF parsing or CPU-bound code: offload or queue it.

## 4. Async HTTP clients and connection pools

```python
limits = httpx.Limits(max_connections=100, max_keepalive_connections=20)
timeout = httpx.Timeout(connect=2, read=8, write=5, pool=2)
async with httpx.AsyncClient(base_url="https://api.example", limits=limits,
                             timeout=timeout, follow_redirects=True) as client:
    r = await client.get("/v1/items", params={"limit": 20})
    r.raise_for_status()
    payload = r.json()
```
- Reuse one client/pool across requests (create in FastAPI lifespan); connection pooling avoids TCP/TLS handshakes per call.
- Separate **connect**, **read**, **write**, **pool** and **overall deadline**; all external calls need timeouts.
- Validate upstream status; parse errors are distinct from transport errors; do not log auth headers.

## 5. Bounded fan-out with semaphores

```python
sem = asyncio.Semaphore(20)
async def limited(item):
    async with sem:
        return await fetch(item)
results = await asyncio.gather(*(limited(x) for x in items))
```
Unbounded `gather` over 100k URLs can exhaust sockets, memory, provider quota and DB connections. Bound concurrency per upstream/model and per tenant. Use `asyncio.as_completed` when results can be consumed as they arrive. Preserve original ordering if the response contract requires it (gather does).

## 6. Timeouts, deadlines and cancellation

```python
async with asyncio.timeout(10):                # Python 3.11+: overall deadline
    return await run_pipeline()

# Python 3.10:
await asyncio.wait_for(run_pipeline(), timeout=10)
```
- A **timeout** is a latency budget; choose it from the caller's SLA and propagate a decreasing deadline downstream (don't give every subcall the full 10 s).
- Cancellation raises `asyncio.CancelledError` inside the task. Use `finally` to release resources, then re-raise; don't swallow it with `except BaseException`.
- On client disconnect, cancel work that has no value (but queue durable jobs separately).
- Ensure HTTP client/DB connection is returned to its pool even on timeout (`async with`, `try/finally`).

## 7. Retries, backoff, jitter and idempotency

Retry only **transient** conditions: timeouts, connection resets, 429 (honour `Retry-After`), 502/503/504. Do not retry validation/auth errors, most 4xx, or non-idempotent operations without an idempotency key.

$$d_n = \min(d_{max}, d_{base}\,2^n) + U(0, d_{base})$$

Jitter prevents a thundering herd where many clients retry at once. Set a maximum attempts and an overall deadline; retries increase load, so combine with a circuit breaker and concurrency limit.

```python
async def retry_call(fn, attempts=3, base=0.1, sleep=asyncio.sleep):
    for i in range(attempts):
        try:
            return await fn()
        except (httpx.TimeoutException, httpx.TransportError):
            if i == attempts - 1:
                raise
            await sleep(min(2.0, base * 2**i) + random.random() * base)
```

## 8. Partial failure and structured concurrency

- `asyncio.gather(*tasks)` propagates first exception by default; `return_exceptions=True` returns exceptions as results (inspect each carefully).
- `TaskGroup` cancels siblings if a task fails: appropriate when the whole operation depends on every task.
- Partial-result APIs: catch per-item exceptions and return `{id,status,error}` for failed items; don't silently drop them.
- Use `ExceptionGroup`/`except*` when multiple child tasks fail in TaskGroup.
- **Fallback**: another provider, cached value, smaller model; record which path was used.

## 9. Back-pressure and queues

- A semaphore bounds active work; a bounded `asyncio.Queue(maxsize=N)` bounds pending work and blocks producers when full (back-pressure).
- Do not create an unbounded list of tasks for a huge input; process in batches or use a producer/consumer loop.
- `asyncio.Queue`: `await put`, `await get`, `task_done`, `join`; every get must be balanced by `task_done`.
- In-process queues disappear on process restart; durable jobs belong in Redis Streams, RabbitMQ, Kafka, SQS/Celery (AP7).

## 10. CPU work vs I/O work

```python
# small blocking I/O helper
result = await asyncio.to_thread(sync_fetch, arg)
# process pool for CPU-heavy pure-Python parsing
loop = asyncio.get_running_loop()
result = await loop.run_in_executor(process_pool, parse_cpu_heavy, path)
```
Offloading has serialisation/thread overhead; large OCR/model work should usually become an async job. Use NumPy/PyTorch vectorisation for numerical compute; use `asyncio` to overlap waiting, not to parallelise Python loops.

## 11. Testing async code and measuring concurrency

- `pytest.mark.anyio` or `pytest.mark.asyncio`; inject `sleep`, clock, HTTP transport and upstream functions so tests are deterministic.
- `httpx.MockTransport` can return responses, delays or exceptions without network.
- Test max concurrency with a counter guarded by a lock and a delayed fake; assert peak <= semaphore limit.
- Test cancellation/timeout paths; ensure tasks finish and resources close.
- Measure p50/p95/p99 latency, throughput, queue depth, retries/timeouts and upstream saturation; `asyncio` debug mode detects slow callbacks and forgotten awaits.

## 12. Common async failure modes

| Symptom | Cause/fix |
|---|---|
| All requests stall during one slow call | blocking library inside async route; use async client or sync route/threadpool |
| `coroutine was never awaited` | forgot `await` or task scheduling |
| Too many open connections / 429s | unbounded concurrency; add semaphore, pool limits and provider-specific limit |
| Timeout but work continues | task not cancelled/cleanup missing; use timeout scope and propagate cancellation |
| Hidden errors from `gather` | inspect results / use TaskGroup / per-item result model |
| Duplicate writes after retry | idempotency key / unique constraint / upsert |
| Worker hangs at queue join | missing `task_done()` or consumer died |
| High CPU stalls event loop | move CPU work to process/native service |

## 13. Patterns for AI services

- RAG query: concurrently retrieve from vector and BM25 indexes, but impose per-store timeout and fallback; rerank top candidates; then call LLM with a single overall deadline.
- Parallel tool calls: bound concurrency, validate each result, preserve tool-call IDs, cancel if client disconnects.
- Batch embeddings: batch up to provider token/request limit, rate-limit by tokens, cache by `(model, text_hash)`, checkpoint progress.
- Streaming tokens: async generator yields SSE chunks; always emit final completion/error event and close upstream stream.
- Model serving: queue/batch inference in dedicated service; API returns 202 for large jobs rather than tying up workers.

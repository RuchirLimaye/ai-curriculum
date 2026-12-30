# 08 - Python Software Engineering: Worksheet

Create a practice package `~/sandbox/w08/` (src layout, venv, pytest, ruff, mypy). Reference code: `solutions_code.py`.

## Part A: Concepts
1. Why use the `src/` layout?
2. Difference between `pip install .` and `pip install -e .`.
3. Why separate runtime and dev dependencies? Why commit a lock file for applications?
4. What do type hints do at runtime? Who checks them?
5. `Protocol` vs `ABC`: when to choose which?
6. Why validate data with pydantic at the boundary instead of everywhere?
7. List three properties of a good unit test.
8. Fake vs mock: when is each better?
9. Where should you patch: where an object is defined or where it is used? Why?
10. What is the GIL; what does it mean for threads vs processes?
11. Why does `time.sleep(1)` inside `async def` hurt, and what are two fixes?
12. `gather` vs `TaskGroup`: differences in error handling.
13. Why limit concurrency with a Semaphore?
14. What should be retried and what should not? What is jitter for?
15. Why is idempotency important when you retry?
16. What belongs in structured logs and what must never be logged?
17. Explain dependency injection in one example from an LLM app.
18. What is the "ports and adapters" idea and what problem does it solve?
19. Why measure before optimising? Name two profilers.
20. What does a CI pipeline for a Python service run (in order)?

## Part B: Coding exercises
1. **Types**: write `def top_k(scores: Mapping[str, float], k: int) -> list[tuple[str, float]]` with full typing; make `mypy --strict` pass; add tests including ties and `k` larger than the mapping.
2. **Pydantic**: model `ChatRequest` (messages list with role in {system,user,assistant} and non-empty content, `temperature` 0-2, `max_tokens` 1-4096, no extra fields). Add a validator that the last message must be from `user`. Test valid, invalid, coercion.
3. **Settings**: `Settings` via `pydantic-settings` reading `APP_API_KEY` (SecretStr) and `APP_TIMEOUT` (float, default 10). Test with `monkeypatch.setenv`; assert the secret is not printed.
4. **pytest**: write `slugify(text)` (lowercase, ASCII-fold accents, non-alphanumerics -> `-`, collapse repeats, trim) with 8 parametrised tests, one `pytest.raises`, and a fixture providing a temporary file.
5. **Retry decorator**: `retry(times, base, exceptions)` for sync functions with exponential backoff and jitter; inject `sleep` for tests; verify delays and that non-matching exceptions are not retried.
6. **Async retry**: an `async` version `aretry` with the same behaviour; test with a flaky coroutine.
7. **Concurrency limit**: `async def map_limited(fn, items, limit)` returning results in order with at most `limit` concurrent calls; test peak concurrency.
8. **Timeouts**: write `async def first_success(coros, timeout)` returning the first successful result and cancelling the rest; raise `TimeoutError` if none within `timeout`.
9. **Producer/consumer**: an `asyncio.Queue(maxsize=5)` with 1 producer and 3 consumers processing 50 items; ensure clean shutdown with sentinels and `queue.join()`.
10. **Protocol + DI**: define `LLM` and `Retriever` Protocols, write `answer(question, retriever, llm)` that builds a prompt with citations; test using two tiny fakes (no network).
11. **Context manager**: `Timer` class (and a `@contextmanager` version) that records elapsed time and logs it; test with a fake clock.
12. **Caching**: implement a TTL cache decorator (time injected) and compare with `functools.lru_cache`; test expiry.
13. **Structured logging**: a `logging.Formatter` that emits JSON lines with `time, level, message, request_id` (use `contextvars` for `request_id`).
14. **Profiling**: given a slow function (nested loops finding duplicates in a list of 20k items), profile it with `cProfile`, then fix with a set; show timings.
15. **Package it**: turn exercises 1-4 into an installable package with a CLI entry point `w08 slug "Hello World"`; add `Makefile`, `ruff`, `mypy`, and a GitHub Actions workflow.

## Part C: Debug these
```python
# C1: blocking in async
async def handler():
    time.sleep(2)
    return "ok"
# C2: forgotten await
async def main():
    result = fetch()
    print(result)
# C3: shared state race with threads
counter = 0
def inc():
    global counter
    for _ in range(100000): counter += 1
# C4: swallowed CancelledError
async def worker():
    try: await asyncio.sleep(10)
    except BaseException: pass
# C5: mutable default in dataclass
@dataclass
class Job:
    tags: list[str] = []
# C6: patching the wrong target
# module a.py: from requests import get ; def f(): return get(url)
# test: with patch("requests.get") ...   # f still hits the network?
# C7: retry on everything
@retry(times=5, exceptions=(Exception,))
def create_order(...): ...
# C8: test depends on order / real time
def test_expiry(): cache.set("k", 1, ttl=1); time.sleep(1.1); assert cache.get("k") is None
```
Explain each problem and fix it.

## Part D: Design questions
1. Design a module layout for a RAG service with parsers, chunkers, embedder, vector store, LLM client, API and CLI. Which interfaces (Protocols) would you define and where would DI happen?
2. How would you test code that calls an LLM and must handle malformed JSON output?
3. Design a retry/timeout/circuit-breaker policy for calling an external embedding API with a 100 requests/s limit.
4. Your async service sometimes hangs under load. List 6 things you check.

## Part E: Quick quiz
1. Which command installs your project for development?
2. What flag shows missing lines in coverage?
3. How do you run only tests whose name contains "retry"?
4. What does `asyncio.run` do?
5. Which exceptions should an HTTP client retry by default?

# 08 - Python Software Engineering: Solutions

Runnable reference code for Part B exercises 1, 2, 4-10, 12, 14: [solutions_code.py](solutions_code.py) (all assertions pass). Exercises 3, 11, 13 and 15 are outlined below.

## Part A
1. With `src/`, the package is importable only after installation (`pip install -e .`), so tests run against the real installed package and catch packaging errors (missing files, wrong imports) that a flat layout hides because the current directory is on `sys.path`.
2. `pip install .` copies a built snapshot into site-packages; `-e` links to your source so edits take effect immediately.
3. Dev tools (pytest, ruff) are not needed at runtime and bloat images. A lock file pins exact transitive versions so every environment and deployment is identical; libraries keep ranges so consumers can resolve.
4. Nothing at runtime (they are metadata). Type checkers (mypy, pyright) and IDEs use them; frameworks like pydantic/FastAPI read them to validate or generate schemas.
5. `Protocol`: structural typing, any class with the right methods qualifies, no inheritance (great for fakes and third-party classes). `ABC`: nominal typing with shared implementation and enforced overrides.
6. Boundaries (HTTP, files, LLM output, env) are where untrusted/loose data enters; validating once there lets the interior rely on typed, valid objects and avoids repeated checks.
7. Fast, deterministic, independent, focused on one behaviour, readable name, tests behaviour not implementation, no network/real time.
8. Fake: simple working implementation (in-memory store); good for state-based tests and DI. Mock: verifies interactions (call counts/args); useful for side effects like "email sent". Prefer fakes; over-mocking couples tests to implementation.
9. Where it is **used** (`pkg.module.get`), because `from requests import get` copies the name into the using module; patching the original does not affect that reference.
10. The Global Interpreter Lock lets only one thread run Python bytecode at a time. Threads still help for I/O (lock released while waiting) but not CPU-bound Python; use processes or native libraries for CPU work.
11. It blocks the whole event loop, so all other tasks stall. Use `await asyncio.sleep(1)` or run blocking code with `await asyncio.to_thread(...)` / an executor (or use an async library).
12. `gather` returns results in order and by default propagates the first exception while the other tasks keep running (unless `return_exceptions=True`). `TaskGroup` cancels sibling tasks when one fails and raises an `ExceptionGroup`: safer structured concurrency.
13. To bound resource use and respect rate limits of upstream services; unbounded fan-out exhausts sockets, memory, API quotas and triggers 429s.
14. Retry transient failures (timeouts, connection errors, 429, 5xx); do not retry validation/auth/4xx errors or non-idempotent operations without a key. Jitter randomises delays so many clients do not retry in lockstep (thundering herd).
15. A retry may repeat an operation that already succeeded (response lost). Idempotent operations (or idempotency keys) make repeats harmless (no double charge/duplicate rows).
16. Structured logs: timestamp, level, message, logger, request/trace ID, user/tenant ID (pseudonymous), latency, status, model name/token counts. Never log secrets, API keys, passwords, full PII, or raw sensitive prompts/documents without policy.
17. `answer(question, retriever, llm)` receives its dependencies as arguments; in production pass `QdrantRetriever` and `OpenAILLM`, in tests pass fakes. No global clients.
18. The core defines interfaces (ports) and implements adapters for each external system; the domain code does not import provider SDKs. Changing vendors, mocking in tests and avoiding lock-in become local changes.
19. Intuition misleads; the bottleneck is often elsewhere (I/O, serialisation). Profilers: `cProfile`/`snakeviz`, `py-spy`, `line_profiler`, `scalene`, `tracemalloc`.
20. Checkout, set up Python, install dependencies (cached), lint/format check, type check, unit tests (with coverage), build artefact/Docker image, security scan, publish/deploy.

## Part B notes
- **B3 (settings)**:
  ```python
  class Settings(BaseSettings):
      model_config = SettingsConfigDict(env_prefix="APP_")
      api_key: SecretStr
      timeout: float = 10.0
  def test_settings(monkeypatch):
      monkeypatch.setenv("APP_API_KEY", "sk-secret"); monkeypatch.setenv("APP_TIMEOUT", "2.5")
      s = Settings()
      assert s.timeout == 2.5 and "sk-secret" not in repr(s) and s.api_key.get_secret_value() == "sk-secret"
  ```
- **B11 (timer)**:
  ```python
  class Timer:
      def __init__(self, clock=time.perf_counter): self.clock, self.elapsed = clock, 0.0
      def __enter__(self): self.start = self.clock(); return self
      def __exit__(self, *exc): self.elapsed = self.clock() - self.start; return False
  ```
  Test with a fake clock that returns 1.0 then 3.5, expect `elapsed == 2.5`.
- **B13 (JSON logs)**: a `Formatter.format` returning `json.dumps({"time": ..., "level": record.levelname, "message": record.getMessage(), "request_id": request_id.get()})`, where `request_id = contextvars.ContextVar("request_id", default="-")` is set per request/task.
- **B15**: follow MP8's layout (`pyproject.toml`, `[project.scripts]`, tests, Makefile, CI file).

## Part C
- **C1**: `time.sleep` blocks the loop; use `await asyncio.sleep(2)` (or `await asyncio.to_thread(time.sleep, 2)` for genuinely blocking code).
- **C2**: `fetch()` returns a coroutine that never runs (a "coroutine was never awaited" warning). Use `result = await fetch()`.
- **C3**: `counter += 1` is not atomic; threads interleave and lose updates. Use `threading.Lock`, or avoid shared state (per-thread counters summed at the end, `queue`), or use a process-safe design.
- **C4**: Swallowing `CancelledError` makes the task impossible to cancel/shutdown. Catch `Exception` (not `BaseException`), or in `except asyncio.CancelledError:` do cleanup and **re-raise**.
- **C5**: dataclasses reject mutable defaults (`ValueError`); use `field(default_factory=list)`.
- **C6**: `a.py` did `from requests import get`, so `a.get` is a separate reference; patch `a.get` (`patch("a.get")`) or `import requests` and call `requests.get`. Even better: inject an HTTP client.
- **C7**: Retrying a non-idempotent create can create duplicates, and retrying on every `Exception` hides bugs (validation errors, programming errors). Retry only transient errors and use idempotency keys.
- **C8**: Real sleeping makes the test slow and flaky; inject a clock (`clock=lambda: now["t"]`) and advance it manually, or use a time-freezing library.

## Part D (outline answers)
1. Core package: `domain/` (models, Protocols `Parser`, `Chunker`, `Embedder`, `VectorStore`, `LLM`, `Reranker`), `services/` (ingestion pipeline, query pipeline taking Protocols as constructor/function arguments), `adapters/` (Qdrant, OpenAI, local sentence-transformers, S3), `api/` (FastAPI routers, dependency wiring in one composition root), `cli/`. DI happens in the composition root (`app.py`/FastAPI `Depends`).
2. Unit-test the parsing with a table of malformed outputs (extra text, trailing comma, wrong types) using a fake LLM that returns them; assert the repair/retry loop and final error; keep a separate eval suite that uses the real model.
3. Client-side token bucket/semaphore at <= 100 rps, timeouts (connect 2s, read 10s), exponential backoff with jitter on 429/5xx honouring `Retry-After`, max 3 attempts, circuit breaker (open after N consecutive failures for 30 s), fallback to a cached or local embedding model, metrics for each outcome.
4. Look for blocking calls in async code (profile loop lag), missing timeouts, unbounded fan-out/semaphores, connection pool exhaustion (`httpx` limits), deadlocks or never-finished queues (`join` without `task_done`), swallowed cancellations, synchronous DB drivers, GIL-bound CPU work in handlers, too few workers; use `asyncio` debug mode, `py-spy dump`, and metrics.

## Part E
1. `pip install -e ".[dev]"`
2. `--cov-report=term-missing` (with `--cov=pkg`)
3. `pytest -k retry`
4. Creates a new event loop, runs the coroutine until it completes, then closes the loop.
5. Timeouts, connection errors, and 429/5xx responses (ideally honouring `Retry-After`), for idempotent requests.

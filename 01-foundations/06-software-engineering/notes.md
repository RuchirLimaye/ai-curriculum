# 08 - Python Software Engineering: Notes

Goal: move from scripts to maintainable, tested, typed, packaged and async Python: the skills that make ML/AI code deployable (APIs, workers, pipelines). This module is the bridge to FastAPI, Docker and MLOps.

## Contents
1. Project structure and packaging
2. Dependency and environment management
3. Type hints and static checking
4. Data validation with pydantic
5. Testing with pytest
6. Code quality tooling
7. Logging, configuration, secrets
8. Error handling, retries, timeouts, idempotency
9. Concurrency: threads, processes, asyncio
10. asyncio in depth
11. Design principles and patterns
12. Performance: measure, then optimise
13. Documentation, CLI, versioning, release
14. CI basics and Docker preview
15. Code review and professional habits

---

## 1. Project structure and packaging

```
healthwatch/
  pyproject.toml          # metadata, dependencies, tool config (single source of truth)
  README.md  LICENSE  .gitignore  .env.example  Makefile
  src/healthwatch/        # "src layout": forces tests to run against the installed package
    __init__.py  cli.py  checker.py  models.py  config.py
  tests/
    conftest.py  test_checker.py
  .github/workflows/ci.yml
  Dockerfile
```
- **Module** = file; **package** = directory with `__init__.py`; **distribution** = what you `pip install`.
- **`pyproject.toml`** (PEP 517/621) replaces `setup.py`/`requirements.txt` for libraries and apps: `[project]` (name, version, dependencies, optional-dependencies, scripts), `[build-system]`, `[tool.*]` (ruff, mypy, pytest).
- **Entry points** (`[project.scripts] mytool = "pkg.cli:main"`) create commands on install. `python -m pkg` works with `__main__.py`.
- **Editable install** `pip install -e .` for development.
- **Layering**: keep **pure logic** (no I/O) separate from **adapters** (HTTP, DB, files) and from **entry points** (CLI/API). This is the most important structural habit: it makes testing easy and lets you swap implementations (vector DB, LLM provider).
- **Avoid**: giant `utils.py`, circular imports, import-time side effects (network calls, reading env), mutable globals.
- **Versioning**: semantic versioning; single version source; changelog.
- Notebooks and scripts import from the package; they don't hold the logic.

## 2. Dependency and environment management

| Tool | Use |
|---|---|
| `venv` + `pip` | built in, baseline |
| **`uv`** | very fast installer/resolver/runner: `uv venv`, `uv add httpx`, `uv sync`, `uv run pytest`, `uv lock` |
| `poetry` / `pdm` / `hatch` | project managers with lock files |
| `pip-tools` | compile pinned `requirements.txt` from loose requirements |
| `pipx` | install CLI tools in isolation |
| `pyenv` / `uv python` | manage Python versions |
| conda/mamba | non-Python binary dependencies (CUDA, geospatial) |

Principles: **separate runtime and dev dependencies**; **pin** exact versions for apps (lock file), allow ranges for libraries; commit the lock file; rebuild environments from scratch regularly; one venv per project; never `sudo pip`; scan dependencies (`pip-audit`, Dependabot). In Docker, install dependencies before copying source to exploit layer caching.

## 3. Type hints and static checking

```python
from collections.abc import Callable, Iterable, Iterator, Sequence, Mapping
from typing import Any, Literal, Protocol, TypeAlias, TypedDict, TypeVar, Generic, Self, overload

def mean(xs: Sequence[float]) -> float: ...
def find(users: Iterable["User"], id: int) -> "User | None": ...          # 3.10+: X | None
Mode = Literal["train", "eval"]
Vector: TypeAlias = list[float]

class Row(TypedDict):                      # dict with known keys
    id: int
    name: str

T = TypeVar("T")
def first(xs: Sequence[T]) -> T: return xs[0]       # 3.12: def first[T](xs: Sequence[T]) -> T

class Embedder(Protocol):                  # structural typing ("duck typing" with checks)
    def embed(self, texts: list[str]) -> list[list[float]]: ...

Handler = Callable[[str], int]
```
- Type hints are **not enforced at runtime**; **mypy** / **pyright** (Pylance) check them statically. Run in CI. Start lenient, tighten gradually (`--strict` for new code).
- Use `X | None` and handle `None` explicitly (narrowing with `if x is None:` / `assert x is not None`).
- Prefer abstract parameter types (`Sequence`, `Mapping`, `Iterable`) and concrete return types (`list`).
- `Protocol` for interfaces (swap an LLM client for a fake in tests); `ABC` when you want inheritance and enforced methods.
- `dataclass`, `NamedTuple`, `TypedDict`, `pydantic.BaseModel`: choose by need (see below).
- Avoid `Any`; use `object` or generics; `# type: ignore[code]` sparingly with a reason.
- Runtime type-driven libraries: pydantic, FastAPI (request/response models), typer (CLI from signatures).

## 4. Data validation with pydantic (v2)

```python
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict, HttpUrl, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

class Chunk(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    id: str
    text: str = Field(min_length=1, max_length=8000)
    score: float = Field(0.0, ge=0, le=1)
    source: HttpUrl | None = None
    tags: list[str] = []

    @field_validator("text")
    @classmethod
    def strip(cls, v: str) -> str: return v.strip()

try:
    c = Chunk.model_validate({"id": "1", "text": " hi ", "score": "0.7"})   # coerces "0.7" -> 0.7
except ValidationError as e:
    print(e.errors())

c.model_dump(); c.model_dump_json(); Chunk.model_json_schema()

class Settings(BaseSettings):                       # env vars + .env, typed
    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_")
    openai_api_key: SecretStr
    qdrant_url: HttpUrl = "http://localhost:6333"
    debug: bool = False
```
- **Why**: validate data at the **boundary** (API requests, config, LLM structured outputs, files); inside the code trust typed objects.
- LLM structured output: define a model, pass `Model.model_json_schema()` to the LLM, parse with `model_validate_json`, retry on `ValidationError`.
- **dataclass vs pydantic**: dataclasses are lightweight containers without validation; pydantic validates/coerces and serialises (JSON), the default for APIs.
- Secrets: `SecretStr` avoids printing; never log keys.
- 12-factor config: settings come from environment; `.env.example` committed, `.env` ignored.

## 5. Testing with pytest

```python
# tests/test_slug.py
import pytest
from mylib import slugify

def test_basic():
    assert slugify("Hello World") == "hello-world"

@pytest.mark.parametrize("raw, expected", [("A  B", "a-b"), ("Ünï", "uni"), ("", "")])
def test_cases(raw, expected):
    assert slugify(raw) == expected

def test_raises():
    with pytest.raises(ValueError, match="must be str"):
        slugify(123)

def test_float():
    assert 0.1 + 0.2 == pytest.approx(0.3)
```
**Fixtures** (setup/teardown, dependency injection by argument name):
```python
@pytest.fixture
def store(tmp_path):                         # built-in: temporary directory
    s = FileStore(tmp_path / "db.json")
    yield s
    s.close()

def test_env(monkeypatch):                   # built-in: patch env, attrs, functions
    monkeypatch.setenv("APP_DEBUG", "1")

def test_output(capsys): print("x"); assert capsys.readouterr().out == "x\n"
def test_logs(caplog): ...
```
**Test types**: unit (fast, isolated), integration (real DB/service via Docker/testcontainers), end-to-end (API + stack), property-based (`hypothesis`), snapshot, performance/load (Locust, k6), **evaluation tests** for ML/LLM (golden datasets, thresholds).
**Test pyramid**: many unit, fewer integration, few e2e.
**Principles**: arrange-act-assert; one behaviour per test; test behaviour, not implementation; deterministic (seed randomness, freeze time, no real network: use `httpx.MockTransport`, `respx`, `responses`, or fakes); independent tests; fast; readable names (`test_5xx_is_retried_then_recovers`).
**Mocking**: prefer **fakes** (a simple in-memory implementation) and dependency injection over deep `unittest.mock.patch`; patch where an object is **used**, not defined. Mock external boundaries (network, clock, LLM), not your own logic.
**Async tests**: `pytest-asyncio` (`@pytest.mark.asyncio`) or `anyio` (`@pytest.mark.anyio`).
**Coverage**: `pytest --cov=pkg --cov-report=term-missing`; a quality signal, not a goal (aim 80-90% on logic, test edge cases).
**Test data**: factories, small fixtures, files under `tests/data`.
**LLM apps**: mock the LLM for unit tests (fixed responses), record/replay (VCR-style cassettes), and separate slow **evals** that call real models.
**Running**: `pytest -x -q -k name -m "not slow" -n auto (xdist) --lf (last failed)`.

## 6. Code quality tooling

| Tool | Purpose | Command |
|---|---|---|
| **ruff** | linter + formatter (replaces flake8, isort, black) | `ruff check . --fix`, `ruff format .` |
| mypy / pyright | static typing | `mypy src` |
| pytest + coverage | tests | `pytest --cov` |
| pre-commit | run checks before each commit | `pre-commit install` |
| bandit / ruff `S` | security linting | |
| pip-audit | vulnerable dependencies | |
| commitizen / conventional commits | consistent history | |
| `python -X dev`, `-W error` | surface warnings | |

Order in CI: lint -> type check -> tests -> build. Keep the same commands in `Makefile` so local = CI.

## 7. Logging, configuration, secrets

```python
import logging
log = logging.getLogger(__name__)          # module-level logger named after the module
log.info("indexed %d docs in %.1fs", n, secs)     # lazy formatting, no f-string
log.exception("failed to embed")                  # inside except: includes traceback
```
- Configure logging **once** in the entry point (`logging.basicConfig`, `dictConfig`); libraries never configure handlers.
- Levels: DEBUG (details), INFO (milestones), WARNING (unexpected but handled), ERROR (operation failed), CRITICAL.
- **Structured/JSON logs** (`structlog`, `python-json-logger`) with fields: timestamp, level, message, `request_id`, user/tenant, latency; essential for aggregation (Loki/ELK/Datadog). Correlation IDs via `contextvars`.
- **Never log**: secrets, tokens, full PII, whole prompts in production without policy.
- **Configuration order**: defaults < config file < environment variables < CLI flags. Validate at start; fail fast on bad config.
- **Secrets**: env vars / secret manager (Vault, AWS Secrets Manager), not in code, images or Git.

## 8. Error handling, retries, timeouts, idempotency

- **Fail fast, handle at boundaries**: raise exceptions with context; catch at the layer that can do something (retry, fallback, user message).
- **Custom exception hierarchy**: `class AppError(Exception)`, `NotFound(AppError)`, `UpstreamError(AppError)`; map to HTTP codes in the API layer.
- **Transient vs permanent errors**: retry network errors, timeouts, 429/5xx; do **not** retry validation errors/4xx.
- **Exponential backoff with jitter**: delay = base * 2^attempt + random(0, base); cap the maximum; respect `Retry-After`; limit attempts. Libraries: `tenacity`, `backoff`.
- **Timeouts everywhere** (connect/read/total); a call without a timeout is a bug.
- **Circuit breaker**: stop calling a failing dependency for a while; **fallbacks** (cached/smaller model); **bulkheads** (limit concurrency per dependency); **graceful degradation**.
- **Idempotency**: operations safe to repeat (important with retries and queues): idempotency keys, upserts, deduplication by content hash.
- **Resource safety**: context managers (`with`), `try/finally`, `contextlib.ExitStack`, `atexit`; signal handling (`SIGTERM`) for graceful shutdown in containers.
- **Validation vs exceptions**: use exceptions for exceptional cases; return `None`/`Result` objects for expected absence.

## 9. Concurrency: threads, processes, asyncio

| Model | Best for | Notes |
|---|---|---|
| `threading` / `ThreadPoolExecutor` | blocking I/O (HTTP with `requests`, DB drivers, file I/O) | GIL prevents parallel Python bytecode, but I/O releases it |
| `multiprocessing` / `ProcessPoolExecutor` | CPU-bound pure Python (parsing, feature engineering) | separate memory; pickling cost; start method issues |
| `asyncio` | many concurrent I/O tasks (thousands of sockets) | single thread, cooperative; needs async libraries |
| C-extension libs (NumPy, PyTorch, pandas) | numeric work | release the GIL internally |
| Ray / Dask / Celery | distributed tasks | beyond one machine |

- **GIL**: only one thread executes Python bytecode at a time (CPython); free-threaded builds exist (3.13+ experimental).
- Rule: **I/O-bound -> asyncio or threads; CPU-bound -> processes or native libraries**; GPU inference -> batching and a dedicated server (vLLM, Triton), not Python threads.
- Race conditions and shared state: use locks (`threading.Lock`), queues (`queue.Queue`, `asyncio.Queue`), immutable data, or message passing.
- `concurrent.futures`:
  ```python
  from concurrent.futures import ThreadPoolExecutor, as_completed
  with ThreadPoolExecutor(max_workers=8) as pool:
      futures = {pool.submit(fetch, u): u for u in urls}
      for f in as_completed(futures): print(futures[f], f.result())
  ```

## 10. asyncio in depth

```python
import asyncio, httpx

async def fetch(client: httpx.AsyncClient, url: str) -> int:
    r = await client.get(url, timeout=5)           # await = yield control while waiting for I/O
    return r.status_code

async def main() -> None:
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(*(fetch(client, u) for u in urls), return_exceptions=True)

asyncio.run(main())                                # entry point: creates and closes the event loop
```
```mermaid
sequenceDiagram
    participant L as Event loop
    participant A as Task A
    participant B as Task B
    L->>A: run until first await
    A-->>L: awaiting socket (yield)
    L->>B: run until first await
    B-->>L: awaiting socket (yield)
    Note over L: I/O ready events
    L->>A: resume with response
    L->>B: resume with response
```
Core concepts:
- **Coroutine** (`async def`) returns an awaitable; nothing runs until awaited or scheduled as a **Task** (`asyncio.create_task`).
- **Event loop** runs tasks cooperatively; a task runs until it `await`s. **A blocking call inside async code freezes everything** (e.g. `time.sleep`, `requests.get`, heavy CPU): use `await asyncio.sleep`, async libraries, or `await asyncio.to_thread(blocking_fn)` / `loop.run_in_executor`.
- **Structured concurrency** (3.11+): `async with asyncio.TaskGroup() as tg: tg.create_task(...)`: if one task fails, the others are cancelled and errors are grouped (`ExceptionGroup`, `except*`).
- **gather vs TaskGroup vs wait**: `gather` collects results in order (use `return_exceptions=True` to keep going); `TaskGroup` is safer; `asyncio.as_completed` yields as they finish.
- **Limit concurrency** with `asyncio.Semaphore(n)` (don't launch 10,000 requests at once; respect rate limits).
- **Timeouts and cancellation**: `async with asyncio.timeout(5):` (3.11+) or `await asyncio.wait_for(coro, 5)`; cancellation raises `CancelledError` inside the task: do cleanup in `finally` and re-raise; don't swallow it.
- **Queues** for producer/consumer pipelines: `asyncio.Queue(maxsize=100)` provides back-pressure.
- **Async generators / streaming**: `async for chunk in stream:`; FastAPI `StreamingResponse` for token streaming.
- **Sync/async boundary**: don't call `asyncio.run` inside a running loop (Jupyter already has one: use `await` directly or `nest_asyncio`); don't mix blocking DB drivers in async endpoints.
- **Testing**: `pytest-asyncio`/`anyio`; inject `sleep` so tests do not wait (see MP8).
- **Debug**: `asyncio.run(main(), debug=True)`, `PYTHONASYNCIODEBUG=1`, watch for "coroutine was never awaited" warnings.
- **Typical LLM usage**: fan out N model calls with a semaphore + retries, stream tokens to clients, run ingestion workers consuming a queue.

## 11. Design principles and patterns

- **SOLID** in practice: single responsibility (a function/class does one thing); open/closed (extend via new classes/config, not editing old code); Liskov (subtypes behave like their base); interface segregation (small Protocols); dependency inversion (depend on abstractions; pass dependencies in).
- **Dependency injection** (just pass arguments): `def answer(question: str, retriever: Retriever, llm: LLM)`; in tests pass fakes; in prod pass real clients.
- **Ports and adapters (hexagonal)**: core logic defines interfaces (`VectorStore`, `LLM`); adapters implement them (`QdrantStore`, `OpenAILLM`). Switching providers touches adapters only.
- **Patterns you will use**: Strategy (swap chunkers/rerankers), Factory (build client from config), Adapter, Repository (data access), Decorator (retry/cache/log), Observer/events, Pipeline (chain steps), Builder, Singleton avoided (use dependency injection instead of globals), Circuit breaker.
- **Composition over inheritance**; **YAGNI** (do not build what you do not need); **DRY** without premature abstraction (rule of three); **KISS**.
- **Pure functions + immutable data** simplify concurrency and tests.
- **Naming and size**: descriptive names, small functions (~20 lines), few parameters (group into dataclasses), early returns, avoid deep nesting, comments explain *why*.
- **Anti-patterns**: god classes, global state, import-time side effects, stringly-typed code, catching `Exception` silently, copy-paste, over-engineering.

## 12. Performance: measure, then optimise

1. Define a target (latency p95, throughput, memory).
2. **Measure**: `time.perf_counter`, `timeit`, `cProfile` + `snakeviz`, `py-spy` (sampling profiler for running processes), `line_profiler`, `memory_profiler`/`tracemalloc`, `scalene`.
3. Fix the biggest cost first: algorithm/data structure (O(n^2) -> O(n)), I/O batching and caching, vectorisation (NumPy), avoiding repeated parsing/serialisation, connection reuse, concurrency for I/O, native extensions or **Numba/Cython/Rust** for hot loops.
4. **Caching**: `functools.lru_cache` (in-process, pure functions), `cachetools` TTL cache, Redis (shared), HTTP caching; define invalidation.
5. **Batching** for embedding/LLM calls and DB writes; **streaming** for large data (generators).
6. Memory: avoid loading everything; use iterators; `__slots__`/dataclass(slots=True) for many small objects; `float32` arrays.
7. Re-measure; keep a benchmark test to prevent regressions.

## 13. Documentation, CLI, versioning, release

- **Docs**: README (what, why, install, quickstart, config, development), docstrings (Google/NumPy style), examples, architecture diagram, ADRs (architecture decision records). Tools: MkDocs Material, Sphinx. Keep docs near code and tested (`doctest`, README snippets).
- **CLI**: `argparse` (stdlib), `typer` (type-hint driven), `click`; sub-commands, `--help`, exit codes, stderr for errors, `--json` for machine output.
- **Versioning**: SemVer; tag releases (`git tag v1.2.0`); changelog (Keep a Changelog); deprecate before removing.
- **Build/publish**: `python -m build`, `twine upload` (or `uv publish`); private indexes; or build a Docker image instead for apps.

## 14. CI basics and Docker preview

- CI pipeline: checkout -> set up Python -> install -> lint -> type check -> test -> build artefact/image -> (deploy). See `mini-project/ci.example.yml`.
- Docker preview (module in 07-devops-mlops):
  ```dockerfile
  FROM python:3.12-slim
  WORKDIR /app
  COPY pyproject.toml ./
  RUN pip install --no-cache-dir .            # deps layer cached until pyproject changes
  COPY src ./src
  CMD ["python", "-m", "healthwatch", "targets.toml"]
  ```
- Reproducibility: pinned lock file, same Python version everywhere, tests run in CI on every PR.

## 15. Code review and professional habits

- Small PRs, descriptive titles, tests included, run `make check` before pushing.
- Reviewing: correctness, edge cases, readability, naming, tests, security (input validation, secrets), performance hot spots, backward compatibility.
- Write the failing test first when fixing a bug (regression test).
- Prefer boring, explicit code. Delete dead code. Leave the campsite cleaner.
- Keep a decision log; automate repetitive tasks; learn your debugger and profiler; read source code of your dependencies.

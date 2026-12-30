# 08 - Python Software Engineering: Cheatsheet

## Project skeleton
```
proj/ pyproject.toml README.md Makefile .env.example .gitignore
      src/pkg/{__init__,cli,core,models,adapters}.py   tests/{conftest,test_core}.py   .github/workflows/ci.yml
```
```toml
[project]
name = "pkg"; version = "0.1.0"; requires-python = ">=3.11"
dependencies = ["httpx>=0.27", "pydantic>=2.6"]
[project.optional-dependencies]
dev = ["pytest", "ruff", "mypy"]
[project.scripts]
pkg = "pkg.cli:main"
[tool.ruff]
line-length = 100
[tool.mypy]
strict = true
```
```bash
uv venv && uv pip install -e ".[dev]"        # or: python -m venv .venv && pip install -e ".[dev]"
ruff check . --fix && ruff format . && mypy src && pytest -q
```

## Types
```python
def f(x: int, y: str | None = None, *items: float, **opts: Any) -> list[str]: ...
from collections.abc import Sequence, Mapping, Iterable, Iterator, Callable
from typing import Protocol, Literal, TypedDict, TypeVar, Any, Self
class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...
Mode = Literal["train", "eval"]
```
Narrowing: `if x is None: raise ...`; avoid `Any`; `# type: ignore[code]  # reason`.

## pydantic v2
```python
class M(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: int; name: str = Field(min_length=1); score: float = Field(0, ge=0, le=1); tags: list[str] = []
    @field_validator("name")
    @classmethod
    def clean(cls, v): return v.strip()
M.model_validate(d)  M.model_validate_json(s)  m.model_dump()  m.model_dump_json()  M.model_json_schema()
class Settings(BaseSettings): model_config = SettingsConfigDict(env_file=".env"); api_key: SecretStr
```

## pytest
```python
def test_x(): assert f(1) == 2
@pytest.mark.parametrize("a,b", [(1, 2), (3, 4)])
def test_p(a, b): ...
with pytest.raises(ValueError, match="msg"): ...
assert x == pytest.approx(0.3, rel=1e-6)
@pytest.fixture
def thing(tmp_path): ...; yield obj; ...cleanup
monkeypatch.setenv("K","v"); monkeypatch.setattr(mod, "fn", fake); capsys.readouterr(); caplog.text
@pytest.mark.anyio / @pytest.mark.asyncio
```
`pytest -x -q -k expr -m "not slow" --lf --maxfail=1 -n auto --cov=pkg --cov-report=term-missing -vv -s`

## Mock/fake rules
Fake > mock. Inject dependencies. Patch where used. Mock boundaries (network, time, LLM), not your logic.
`httpx.MockTransport(handler)`; `unittest.mock.patch("pkg.mod.func")`; freeze time with `freezegun`/`time-machine`.

## Logging
```python
log = logging.getLogger(__name__); log.info("n=%d", n); log.exception("boom")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
```

## Errors and retries
```python
class AppError(Exception): ...
delay = min(cap, base * 2 ** attempt) + random.random() * base      # backoff + jitter
retry on: timeouts, connection errors, 429, 5xx.  not on: 400, 401, 403, 404, 422.
asyncio.timeout(5) / asyncio.wait_for(coro, 5) / httpx timeout=
```

## Concurrency choice
| Workload | Use |
|---|---|
| many HTTP/DB calls | asyncio (async libs) or ThreadPoolExecutor |
| CPU-bound Python | ProcessPoolExecutor / multiprocessing |
| numeric | NumPy/PyTorch (native) |
| distributed | Celery / Ray / Dask |

## asyncio
```python
async def main():
    sem = asyncio.Semaphore(10)
    async def one(u):
        async with sem:
            return await fetch(u)
    async with asyncio.TaskGroup() as tg:                     # 3.11+
        tasks = [tg.create_task(one(u)) for u in urls]
    results = [t.result() for t in tasks]
asyncio.run(main())
await asyncio.gather(*coros, return_exceptions=True)    await asyncio.to_thread(blocking_fn, arg)
q = asyncio.Queue(maxsize=100); await q.put(x); x = await q.get(); q.task_done(); await q.join()
async with asyncio.timeout(3): ...
```
Never block the loop: no `time.sleep`, `requests`, heavy CPU inside `async def`. Handle `CancelledError` (cleanup + re-raise).

## Profiling
`python -m cProfile -s cumtime script.py` | `py-spy top --pid N` | `python -m timeit -s "setup" "stmt"` | `tracemalloc` | `%timeit`

## Patterns quick map
| Need | Pattern |
|---|---|
| swap implementation (LLM, DB) | Protocol + dependency injection |
| add retry/cache/log | decorator |
| choose algorithm at runtime | strategy |
| build from config | factory |
| isolate third-party API | adapter |
| chain processing steps | pipeline |

## Quality checklist before pushing
`ruff check . && ruff format --check . && mypy src && pytest -q` (or `make check`), no secrets, tests for new behaviour, README updated, small focused commit.

## Pitfalls
Blocking call in async code; no timeouts; swallowing exceptions; retrying non-idempotent calls blindly; global mutable state; import-time side effects; tests that hit the network; logging secrets; unpinned dependencies; over-mocking; giant functions.

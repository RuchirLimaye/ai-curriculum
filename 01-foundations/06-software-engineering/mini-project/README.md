# MP8 - healthwatch: Async URL Health Checker (typed, tested, packaged)

**Module:** 08 Python software engineering | **Needs:** Python 3.11+ (`httpx`, `pydantic`; dev: `pytest`, `anyio`, `mypy`, `ruff`)

## Goal
Build a small but professional Python package: `src/` layout, `pyproject.toml`, entry point, pydantic-validated configuration, async concurrency with bounded parallelism, retries with exponential backoff, strict typing, offline tests (mocked HTTP), linting, Makefile and CI. It is the template for every later service (APIs, workers, RAG ingestion).

## Files
| Path | Purpose |
|---|---|
| `pyproject.toml` | metadata, dependencies, `healthwatch` command, ruff/mypy/pytest config |
| `src/healthwatch/models.py` | pydantic models: `Target`, `Settings` (with unique-name validator), `CheckResult` |
| `src/healthwatch/checker.py` | `check_target` (retry logic) and `run_checks` (semaphore + gather) |
| `src/healthwatch/report.py` | TOML loading, summary, table/JSON rendering |
| `src/healthwatch/cli.py` | argparse CLI, exit codes, logging setup |
| `src/healthwatch/__main__.py` | `python -m healthwatch` |
| `tests/test_healthwatch.py`, `tests/conftest.py` | 14 tests, all offline |
| `targets.example.toml` | sample configuration |
| `Makefile`, `ci.example.yml` | developer commands and a GitHub Actions workflow (copy to `.github/workflows/ci.yml`) |

## Run
```bash
cd mini-project
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
healthwatch targets.example.toml                 # needs internet; or: python -m healthwatch ...
healthwatch targets.example.toml --json --retries 0
make check                                       # ruff + mypy --strict + pytest
```
Exit codes: `0` all healthy, `1` at least one check failed, `2` configuration error. Sample output:
```
NAME                  STATUS  CODE  MS      TRIES  DETAIL
example               OK      200   671.9   1
httpbin-404-expected  OK      404   833.1   1
httpbin-slow          FAIL    -     4425.6  3      timeout

2/3 healthy, p95 latency 4425.6 ms
```

## How it works

```mermaid
flowchart TD
    CLI[cli.main] --> CFG[load_settings: TOML -> pydantic Settings]
    CFG -->|invalid| E2[stderr message, exit 2]
    CFG --> RUN[asyncio.run: run_checks]
    RUN --> SEM[Semaphore concurrency limit]
    SEM --> T1[check_target A]
    SEM --> T2[check_target B]
    SEM --> T3[check_target C]
    T1 --> CL[httpx.AsyncClient shared]
    T2 --> CL
    T3 --> CL
    T1 --> RES[CheckResult list, order preserved]
    T2 --> RES
    T3 --> RES
    RES --> OUT[table or JSON]
    OUT --> EX[exit 0 or 1]
```

### Retry logic (the heart of `check_target`)
```mermaid
flowchart TD
    A[attempt n] --> R[GET with per-target timeout]
    R -->|timeout / transport error| F[record error]
    R -->|status < 500 or == expected| D[definitive: stop]
    R -->|5xx unexpected| F2[record 'HTTP 5xx']
    F --> Q{attempts left?}
    F2 --> Q
    Q -->|yes| S[sleep base * 2^(n-1) + jitter * base] --> A
    Q -->|no| END[stop]
    D --> BODY{contains text required?}
    BODY --> END
```
Design decisions to understand:
- **What to retry**: network errors, timeouts and unexpected 5xx (transient). A 404/401 will not heal itself, so it returns immediately (the test `test_unexpected_4xx_is_not_retried` asserts exactly one call).
- **Exponential backoff + jitter**: delays 0.2, 0.4, 0.8 s... plus a random fraction so many clients do not retry in lockstep. The `sleep` and `jitter` functions are **injected parameters** with real defaults, so tests run instantly and deterministically (`test_5xx_is_retried_then_recovers` asserts delays `[0.1, 0.2]`).
- **Per-target `expected_status`**: some health endpoints legitimately return 404/401; success means "matches what you expected".
- **Body check** (`contains`): catches the "200 OK but the app is broken" case.
- **Latency** is the total time including retries (`time.perf_counter`).

### Concurrency
`run_checks` wraps each check with `async with semaphore` and uses `asyncio.gather` (order preserved). One shared `httpx.AsyncClient` gives connection pooling. The test `test_concurrency_is_bounded_and_order_preserved` uses a custom async transport counting active requests and asserts the peak equals the limit (3) for 12 targets.

### Validation with pydantic
`Target` and `Settings` use `extra="forbid"` so typos in the TOML file (e.g. `timout_s`) fail loudly; ranges (`ge`, `le`, `gt`) and `HttpUrl` catch bad values; a `field_validator` enforces unique names. The CLI converts `ValidationError`, `TOMLDecodeError` and `OSError` into clear messages and exit code 2 instead of tracebacks.

### Testing strategy
- No real network: `httpx.MockTransport(handler)` returns canned responses or raises `httpx.ReadTimeout`/`ConnectError`.
- Async tests use the `anyio` pytest plugin (`pytestmark = pytest.mark.anyio` + `anyio_backend` fixture).
- The CLI is tested by calling `main(argv, transport=...)` and reading `capsys`: no subprocess needed. The `transport` parameter exists solely to make this testable (dependency injection).
- Typed strictly: `mypy --strict` with the pydantic plugin passes.

## Tasks
Core:
1. Run everything; read the code and trace one failing target through `check_target`.
2. Add `method` (GET/HEAD) and `headers` to `Target`; extend tests.
3. Add a `--watch SECONDS` option that repeats checks forever, printing only state changes (OK -> FAIL); handle Ctrl+C gracefully; test the diffing function separately.
4. Add structured JSON logging (one line per check with `request_id`) using `contextvars`.

Extensions (pick 2):
- **Rate limit** per host (token bucket) to be polite to targets.
- **Circuit breaker**: skip a target for N seconds after K consecutive failures.
- **Prometheus metrics**: expose `/metrics` via `prometheus_client` (`healthwatch_up{target}`, latency histogram) in watch mode.
- **FastAPI wrapper**: `POST /check` with the same models; reuse `run_checks`.
- **Dockerfile** (multi-stage, non-root) and `docker run` with a mounted config.
- **Alerting**: send a Slack webhook (URL from env var) when a target flips to FAIL, with deduplication.
- **Switch backend**: re-implement `check_target` with `aiohttp` behind the same interface to experience the adapter idea.
- **Property-based tests** with `hypothesis` for backoff delays (monotonic, capped).
- **Publish** to TestPyPI or a private index; add `uv.lock`.

## Acceptance checklist
- [ ] `make check` is green (ruff, mypy strict, 14+ tests)
- [ ] You can explain each injected dependency (`sleep`, `jitter`, `transport`) and why it exists
- [ ] You can explain retry vs no-retry decisions and why jitter is used
- [ ] You can explain why blocking calls are forbidden in this async code
- [ ] CI workflow runs on every push/PR in your own repo

## Troubleshooting
| Problem | Fix |
|---|---|
| `healthwatch: command not found` | activate the venv; `pip install -e ".[dev]"` |
| `ModuleNotFoundError: healthwatch` in tests | install with `-e`; src layout needs installation |
| `anyio` tests skipped/failing | ensure `anyio` is installed and `tests/conftest.py` defines `anyio_backend` |
| Mypy complains about pydantic | `plugins = ["pydantic.mypy"]` in `[tool.mypy]` |
| Everything times out | check proxy/firewall; increase `timeout_s`; try `--retries 0 -v` |

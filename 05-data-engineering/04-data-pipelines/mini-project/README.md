# DMP4 - minidag: Build a Tiny Orchestrator to Understand Airflow, Prefect and Dagster

**Module:** 02-data / 04 Pipelines and orchestration | **Needs:** Python 3.10+ (stdlib only); `pytest` for tests; optional `prefect` for the comparison file

## Goal
Implement the core of a workflow orchestrator in about 250 lines, then use it for a small but realistic pipeline. You will build: task registration with dependencies, cycle detection, parallel execution by levels, dependency injection of upstream outputs and parameters, retries with exponential backoff, permanent vs transient errors, failure propagation, fingerprint-based caching (skip unchanged work), and a persistent run history. Afterwards, Airflow/Prefect/Dagster concepts map onto things you have built yourself.

## Files
| File | Purpose |
|---|---|
| `minidag.py` | `DAG`, `Task`, `StateStore` (SQLite cache + history), `PermanentError`, `RunResult` |
| `pipeline.py` | example DAG: extract reviews -> validate -> clean -> (features, sentiment) -> report |
| `prefect_version.py` | the same pipeline with Prefect `@flow`/`@task` (comparison; not run in tests) |
| `tests/test_minidag.py` | 11 tests: levels, DI, cycles, parallelism, retries/backoff, permanent errors, skipping, caching, code-version invalidation, history, end-to-end, CLI |

## Run
```bash
cd mini-project
python pipeline.py --day 2025-03-14            # every task runs
python pipeline.py --day 2025-03-14            # all cached except the report (side effect)
python pipeline.py --day 2025-03-15 --flaky    # new partition; sentiment fails twice, then succeeds
python pipeline.py --day 2025-03-14 --force    # ignore the cache
pytest
```
Output of the second run:
```
levels: [['extract'], ['validate'], ['clean'], ['features', 'sentiment'], ['report']]
run a7e68c8f params={'day': '2025-03-14'} -> OK
  extract          cached   attempts=0     0.0 ms
  ...
  sentiment        cached   attempts=0     0.0 ms
  report           success  attempts=1     0.6 ms
```

## How it works

### 1. Defining a DAG
```python
dag = DAG("reviews", store=StateStore("state.db"))

@dag.task()
def extract(day: str) -> list[dict]: ...

@dag.task(deps=["extract"], retries=3, retry_base_s=0.05)
def sentiment(extract: list[dict]) -> list[dict]: ...
```
The decorator stores a `Task(name, fn, deps, retries, cache, version)`. Arguments are **injected by name**: upstream outputs under the dependency's name, run parameters (e.g. `day`) under their own name; a task receives only the arguments in its signature (`_call` uses `inspect.signature`). Airflow's TaskFlow API and Dagster assets work the same way.

### 2. Planning: levels and cycle detection
```mermaid
flowchart LR
    subgraph L0[level 0]
        E[extract]
    end
    subgraph L1[level 1]
        V[validate]
    end
    subgraph L2[level 2]
        C[clean]
    end
    subgraph L3[level 3: parallel]
        F[features]
        S[sentiment]
    end
    subgraph L4[level 4]
        R[report]
    end
    E --> V --> C
    E --> C
    C --> F --> R
    C --> S --> R
```
`levels()` runs Kahn's algorithm: start with tasks with no unmet dependencies, remove them, repeat. Tasks in one level are independent and run concurrently in a `ThreadPoolExecutor`. If some tasks never become ready, they form (or depend on) a cycle and are reported. Unknown dependencies are rejected before anything runs.

### 3. Executing a task
```mermaid
flowchart TD
    A[task ready] --> U{any upstream failed or skipped?}
    U -->|yes| SK[status skipped]
    U -->|no| FP[fingerprint = hash code + version, params, upstream fingerprints]
    FP --> CH{cache enabled and fingerprint in store?}
    CH -->|yes| CA[status cached: reuse stored output]
    CH -->|no| RUN[call function with injected inputs]
    RUN -->|ok| ST[store output under fingerprint, status success]
    RUN -->|PermanentError| PF[status failed, no retry]
    RUN -->|other exception| RT{attempts left?}
    RT -->|yes| BO[sleep base * 2^n + jitter] --> RUN
    RT -->|no| FL[status failed with error message]
```
- **Fingerprints chain**: each task's fingerprint includes its upstream fingerprints, so a change anywhere upstream (code, params, data) invalidates exactly the affected downstream tasks, like Make, DVC, Bazel and Prefect/Dagster caching. Editing a function's source changes `code_hash()`; `version=` forces invalidation manually.
- **Transient vs permanent**: ordinary exceptions are retried (network, 503, timeouts); `PermanentError` (empty input, schema mismatch) fails immediately, because retrying bad data only wastes time.
- **Failure propagation**: downstream tasks of a failure are `skipped`; independent branches still run (`test_permanent_error_is_not_retried_and_downstream_is_skipped`).
- **Side effects** (`report` writes a file) use `cache=False` and publish atomically (`tmp.replace(path)`).
- **Injected `sleep`/`jitter`** make retry tests instant and deterministic.
- **Thread safety**: worker threads share one SQLite connection, so `StateStore` serialises access with a lock (without it, concurrent writes caused intermittent failures: a real bug found while building this project).

### 4. The example pipeline (`pipeline.py`)
- `extract` is deterministic per logical date (`random.Random(day)`): reruns and backfills produce identical data.
- `validate` computes counts; `clean` deduplicates, drops rows without ratings, normalises text, and **reconciles**: if more rows disappear than duplicates + missing ratings, it raises `PermanentError` (never lose data silently).
- `features` and `sentiment` run in parallel; `sentiment` simulates a flaky external API with `--flaky`.
- `report` aggregates average rating by sentiment and writes `out/report-<day>.json` atomically.

### 5. Mapping to real orchestrators
| minidag | Airflow | Prefect | Dagster |
|---|---|---|---|
| `@dag.task(deps=...)` | `@task` + `>>` / TaskFlow calls | `@task` called inside `@flow` | `@asset(deps=...)` |
| params (`day`) | logical date `ds`, params | flow parameters | partitions (`partition_key`) |
| `levels()` + thread pool | scheduler + executor (Celery/K8s) | task runners | executors |
| retries, backoff | `retries`, `retry_delay`, `retry_exponential_backoff` | `retries`, `retry_delay_seconds` | `RetryPolicy` |
| `PermanentError` | `AirflowFailException` | `Failed` state | `Failure` |
| fingerprint cache | (none built-in) | `cache_key_fn=task_input_hash` | asset versioning / memoisation |
| `StateStore.history` | metadata DB + UI | Prefect API + UI | event log + UI |

## Tasks
Core:
1. Run the three commands above and explain each status in the output.
2. Edit the body of `features` (e.g. add a field); rerun: which tasks re-execute and why?
3. Add a `timeout_s` option per task (run the function in a future and wait with `result(timeout=...)`); a timeout counts as a transient error. Test it.
4. Add a `backfill(start, end)` method that runs the DAG for each day with at most N concurrent days.

Extensions (pick 2):
- **Visualise**: print the DAG as Mermaid text (`flowchart LR` with edges) from `dag.tasks`.
- **Resume from failure**: rerun a failed run and show that successful upstream tasks are served from cache.
- **Dead-letter**: let tasks return rejected records separately and store them in a `rejects` table.
- **Cron scheduler**: a loop that triggers runs at times given by a simple cron expression (or use `schedule`).
- **Run in Prefect**: `pip install prefect` and run `prefect_version.py`; compare UI, retries and caching with minidag.
- **Airflow**: write the same pipeline as an Airflow TaskFlow DAG and test it with `airflow dags test`.
- **RAG ingestion DAG**: rebuild the DMP5 document pipeline as minidag tasks (discover -> parse -> chunk -> index -> eval).

## Acceptance checklist
- [ ] 11 tests pass (run them several times: concurrency bugs are intermittent)
- [ ] You can explain Kahn's algorithm and how cycles are detected
- [ ] You can explain the fingerprint chain and which tasks rerun after a change
- [ ] You can explain transient vs permanent errors and failure propagation
- [ ] You can map each minidag feature to Airflow/Prefect/Dagster

## Troubleshooting
| Problem | Fix |
|---|---|
| Task always cached | change code, bump `version=`, change params, or use `--force` |
| Output not JSON serialisable | the cache stores JSON; return lists/dicts/str/numbers, or paths to files |
| Intermittent failures | shared state between parallel tasks; protect with locks or avoid sharing |
| `TypeError: missing argument` | a task parameter name does not match a dependency or run parameter |

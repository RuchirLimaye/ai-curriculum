# 04 - Pipelines and Orchestration: Cheatsheet

## Principles (memorise)
| Principle | How |
|---|---|
| Idempotent | overwrite partitions, upsert by key, deterministic paths, dedupe keys |
| Deterministic | logical date parameter (not `now()`), pinned versions, seeds |
| Atomic | staging + rename/swap, transactions, table-format commits |
| Incremental | watermarks, partitions, content hashes, CDC |
| Retry wisely | transient only, exponential backoff + jitter, cap attempts |
| Fail loudly | validate in/out, count rejects, dead-letter, alerts |
| Observable | run id, rows in/out, duration, cost, lineage, freshness |
| Small tasks | pass references (paths/ids), not big data |

## Cron
```
# m h dom mon dow
0 2 * * *        daily 02:00
*/15 * * * *     every 15 min
0 6 * * 1-5      weekdays 06:00
0 0 1 * *        monthly
```

## Airflow (TaskFlow)
```python
@dag(schedule="@daily", start_date=pendulum.datetime(2025,1,1,tz="UTC"), catchup=False,
     default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=5)}, max_active_runs=1)
def pipe():
    @task
    def extract(ds=None) -> str: return f"s3://bucket/raw/day={ds}/"
    @task
    def transform(path: str) -> str: ...
    transform(extract())
pipe()
```
`airflow dags test pipe 2025-03-14` | `airflow tasks test pipe extract 2025-03-14` | `airflow dags backfill -s 2025-03-01 -e 2025-03-07 pipe`

## Prefect
```python
@task(retries=3, retry_delay_seconds=[5, 30, 120], cache_key_fn=task_input_hash, cache_expiration=timedelta(days=1))
def step(x): ...
@flow
def run(day: str): futures = step.map(items); ...
```
`prefect server start` | `python flow.py` | `prefect deploy`

## Dagster
```python
@asset(partitions_def=DailyPartitionsDefinition(start_date="2025-01-01"))
def chunks(context): day = context.partition_key
@asset_check(asset=chunks)
def no_empty_chunks(): ...
```
`dagster dev` | materialize/backfill partitions from the UI

## Incremental patterns
| Pattern | Query / logic |
|---|---|
| watermark | `WHERE updated_at > :last_watermark - interval '1 hour'` (overlap) then dedupe |
| partition | process `day=:ds`; overwrite output partition |
| content hash | skip if `sha256(content) == stored_hash` |
| deletes | tombstones / CDC delete events -> delete downstream |
| cache task | fingerprint = hash(code_version, params, upstream fingerprints) |

## Delivery semantics
at-most-once (may lose) | at-least-once (may duplicate: default) | exactly-once (needs transactions + idempotent sink). Make consumers idempotent.

## Kafka quick
topic -> partitions (ordered per partition) -> consumer group (one consumer per partition) -> offsets committed after processing -> lag monitoring -> DLQ for poison messages. Key by entity id for ordering.

## Spark quick
lazy transformations vs actions; avoid shuffles; broadcast small tables; watch skew; `df.explain()`; repartition before writes; single-node DuckDB/Polars first.

## Data quality gates
schema, not null, unique keys, ranges, accepted values, referential integrity, row count vs yesterday (+/- %), freshness; write -> audit -> publish.

## RAG ingestion DAG
`discover -> fetch -> parse -> clean/PII -> chunk -> embed (batched, cached, rate-limited) -> upsert vectors + BM25 -> eval -> publish index version`; handle deletes; record lineage.

## Run record fields
`run_id, pipeline, logical_date, task, status, attempt, started_at, ended_at, rows_in, rows_out, rows_rejected, code_version, params_hash, input_refs, output_refs, cost_usd, error`

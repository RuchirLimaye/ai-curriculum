# 04 - Pipelines and Orchestration: Notes

Goal: design reliable data pipelines (batch and streaming), understand DAG orchestration (Airflow, Prefect, Dagster), and build pipelines that are idempotent, incremental, observable and testable, such as document ingestion for RAG, dataset building and evaluation runs.

## Contents
1. What a data pipeline is; ETL vs ELT
2. Batch, micro-batch and streaming
3. DAGs and orchestration concepts
4. Reliability principles: idempotency, determinism, atomicity, retries
5. Incremental processing, backfills, late data, CDC
6. Data quality inside pipelines
7. Orchestrators: Airflow, Prefect, Dagster (and others)
8. Distributed processing: Spark, Dask, Ray, Beam
9. Streaming: Kafka, consumers, delivery semantics
10. Pipelines for AI systems
11. Observability, lineage and operations
12. Testing pipelines
13. Choosing tools

---

## 1. What a data pipeline is; ETL vs ELT

A pipeline is a sequence of steps that moves and transforms data from sources to destinations on a schedule or in response to events.

| | ETL | ELT |
|---|---|---|
| Order | extract -> transform -> load | extract -> load raw -> transform inside the warehouse/lake |
| Transform engine | pipeline code (Python, Spark) | SQL in warehouse (dbt), DuckDB, Spark SQL |
| Raw data kept | often not | yes (reprocessable) |
| Typical today | ML/document pipelines, complex Python logic | analytics (dbt + Snowflake/BigQuery/DuckDB) |

```mermaid
flowchart LR
    SRC[Sources<br/>DBs, APIs, files, events, SharePoint, S3] --> EXT[Extract / ingest]
    EXT --> RAW[(Raw / bronze)]
    RAW --> TR[Transform<br/>clean, validate, join, enrich]
    TR --> CUR[(Curated / silver-gold)]
    CUR --> SERVE[Serve<br/>warehouse, feature store, vector DB, APIs]
    ORCH{{Orchestrator: schedule, dependencies,<br/>retries, alerts, backfills}} -.-> EXT
    ORCH -.-> TR
    ORCH -.-> SERVE
```

## 2. Batch, micro-batch and streaming

| Mode | Latency | Examples | Tools |
|---|---|---|---|
| Batch | minutes to days | nightly re-index, daily metrics, training sets | Airflow/Prefect/Dagster + Python/SQL/Spark |
| Micro-batch | seconds to minutes | near-real-time dashboards | Spark Structured Streaming, scheduled small batches |
| Streaming | milliseconds to seconds | event processing, fraud, live indexing of new docs | Kafka + consumers, Flink, Kafka Streams, Redis Streams |

Start with batch: simpler to build, test, backfill and reason about. Move to streaming only when the business needs fresher data.

## 3. DAGs and orchestration concepts

A pipeline is a **DAG** (directed acyclic graph): nodes are tasks, edges are dependencies. Acyclic means it always terminates and can be **topologically sorted**.
```mermaid
flowchart LR
    A[extract_docs] --> B[parse]
    B --> C[chunk]
    C --> D[embed]
    C --> E[build_bm25_index]
    D --> F[upsert_vector_db]
    E --> G[publish_index_version]
    F --> G
    G --> H[run_retrieval_eval]
```
| Concept | Meaning |
|---|---|
| Task / op / asset | unit of work (ideally small, idempotent, with clear inputs/outputs) |
| Dependency | task B needs A's output; also data dependencies (asset-based) |
| Schedule / trigger | cron (`0 2 * * *`), interval, event (file arrived, message), manual |
| Run / DAG run | one execution for a logical date / partition |
| Logical date / partition | which data slice the run processes (e.g. `2025-03-14`), not when it ran |
| Retry policy | attempts, backoff, which errors |
| Backfill | run historical partitions (new pipeline, bug fix) |
| Catchup | auto-running missed schedules |
| Sensor | waits for an external condition (file present) |
| Concurrency limits / pools | protect databases/APIs/GPUs from overload |
| SLA / timeout | max duration; alert if exceeded |
| Artifacts / XCom / outputs | passing results between tasks (pass **references** like file paths, not big data) |
| Parameters | run-time configuration |
| Executor / worker | where tasks run (local process, Celery, Kubernetes pods, serverless) |

Orchestrator responsibilities: scheduling, dependency resolution, retries, state tracking, logs, alerts, UI, backfills, secrets/connections. **The orchestrator coordinates; heavy computation runs elsewhere** (Spark, SQL engine, GPU jobs, containers).

## 4. Reliability principles

1. **Idempotency**: running a task twice for the same input/partition yields the same final state (no duplicates). Techniques: overwrite partitions, upserts keyed on natural ids, deterministic output paths, dedupe keys, "delete then insert" in one transaction.
2. **Determinism**: same input + code + config -> same output. Pin versions, seed randomness, avoid `now()` inside transforms (use the logical date parameter).
3. **Atomicity**: outputs appear completely or not at all: write to staging then rename/swap; DB transactions; table-format commits. Readers never see partial results.
4. **Retries with backoff** for transient errors (network, rate limits, 5xx); **no retries** for permanent errors (bad data, bugs): route those to a dead-letter queue and alert.
5. **Small tasks with clear contracts**: input path/partition -> output path/partition. Easier retries and debugging.
6. **Fail loudly**: validate inputs and outputs; never silently drop rows (count and report rejects).
7. **Reproducibility**: record code version (git SHA), config, input versions and output locations for every run (lineage).
8. **Resource safety**: timeouts, concurrency limits, memory limits; process data in chunks/streams.
9. **Exactly-once is hard**: in distributed systems you get at-least-once delivery; make consumers idempotent ("effectively once").

## 5. Incremental processing, backfills, late data, CDC

- **Full refresh**: recompute everything (simple, expensive). **Incremental**: process only new/changed data.
- Incremental strategies:
  - **Watermark / high-water mark**: remember the max `updated_at`/id processed; next run takes rows above it (careful with late or out-of-order updates: use overlap windows).
  - **Partition-based**: each run handles one date partition (`day=2025-03-14`); rerunning a day overwrites it.
  - **Content hashing**: skip items whose hash did not change (documents for RAG; avoids re-embedding).
  - **Change Data Capture (CDC)**: read the DB's change log (Postgres logical replication, Debezium -> Kafka) for inserts/updates/**deletes**.
- **Deletes** matter: if a source document is removed (or a user requests erasure), downstream chunks/embeddings must be deleted too. Track tombstones.
- **Late-arriving data**: events for a past day arrive after it was processed: rebuild the affected partition (idempotent rebuilds make this trivial).
- **Backfill**: run the pipeline for historical partitions, usually with limited concurrency; requires partition-parameterised, idempotent tasks.
- **Memoisation / caching**: skip a task when its inputs and code are unchanged (fingerprint = hash of code version + parameters + upstream output fingerprints). Used by Dagster/Prefect caching, DVC, Make, Bazel and the mini-project.

## 6. Data quality inside pipelines

- **Contracts**: expected schema, types, required fields, value ranges, uniqueness, referential integrity, freshness, volume.
- Checks at boundaries: after extract (source sanity), after transform (business rules), before publish (gate).
- Tools: pydantic/JSON Schema (records), **Pandera** (DataFrames), **Great Expectations**/Soda (suites, docs), dbt tests (`unique`, `not_null`, `relationships`, `accepted_values`), Deequ (Spark).
- **Write-audit-publish (WAP)**: write to staging, audit with checks, publish (swap) only if they pass.
- Quarantine/dead-letter bad records with reasons; alert on reject rate thresholds instead of failing on every single bad record.
- Monitor drift in volume and distributions (sudden zero rows is the most common silent failure).

## 7. Orchestrators

| Tool | Model | Strengths | Notes |
|---|---|---|---|
| **Apache Airflow** | Python-defined DAGs of tasks, scheduler + workers | industry standard, huge operator ecosystem, managed options (MWAA, Cloud Composer, Astronomer) | TaskFlow API (`@task`), datasets/asset-triggered scheduling, pass references not data |
| **Prefect** | Python functions as `@flow`/`@task` | very Pythonic, dynamic workflows, easy local dev, caching, retries, deployments | Prefect Cloud or self-hosted server |
| **Dagster** | **software-defined assets** (data-first) | lineage, partitions, asset checks, strong typing and testing | great for data platforms and ML assets |
| Argo Workflows | Kubernetes-native YAML DAGs, each step a container | k8s scale, GPU jobs | used by Kubeflow Pipelines |
| Kubeflow Pipelines / Vertex Pipelines / SageMaker Pipelines | ML pipelines on k8s/cloud | experiment tracking integration | ML-specific |
| Temporal | durable workflows as code | long-running, stateful, reliable business processes (agents!) | different from data DAGs |
| dbt | SQL transformation DAGs (ELT) | tests, docs, lineage for warehouse SQL | often orchestrated by Airflow/Dagster |
| Mage, Kestra, Luigi, Flyte, Metaflow, ZenML | alternatives | | Flyte/Metaflow/ZenML ML-oriented |
| cron / systemd timers / CI schedules | simple scheduling | zero infrastructure | no dependencies/retries/UI: fine for tiny jobs |

Airflow (TaskFlow):
```python
from airflow.decorators import dag, task
import pendulum

@dag(schedule="0 2 * * *", start_date=pendulum.datetime(2025, 1, 1, tz="UTC"), catchup=False,
     default_args={"retries": 3, "retry_delay": pendulum.duration(minutes=5)})
def ingest_docs():
    @task
    def list_changed(ds=None) -> list[str]:      # ds = logical date string
        ...
    @task
    def parse_and_chunk(paths: list[str]) -> str:
        ...                                       # write chunks to s3://.../day={ds}/; return the path
    @task
    def embed_and_upsert(chunks_path: str) -> None:
        ...
    embed_and_upsert(parse_and_chunk(list_changed()))
ingest_docs()
```
Prefect:
```python
from prefect import flow, task
from prefect.tasks import task_input_hash

@task(retries=3, retry_delay_seconds=[5, 30, 120], cache_key_fn=task_input_hash)
def embed(batch: list[str]) -> list[list[float]]: ...

@flow(log_prints=True)
def ingest(day: str):
    paths = list_changed(day)
    chunks = parse_and_chunk(paths)
    vectors = embed.map(batch_chunks(chunks))      # parallel mapped tasks
    upsert(vectors)
```
Dagster:
```python
from dagster import asset, DailyPartitionsDefinition, AssetExecutionContext
daily = DailyPartitionsDefinition(start_date="2025-01-01")

@asset(partitions_def=daily)
def chunks(context: AssetExecutionContext) -> None:
    day = context.partition_key ...

@asset(partitions_def=daily, deps=[chunks])
def embeddings(context: AssetExecutionContext) -> None: ...
```

## 8. Distributed processing

| Engine | Model | Use |
|---|---|---|
| **Apache Spark / PySpark** | distributed DataFrames + SQL, lazy, cluster | large ETL (TB+), lakehouse (Databricks), joins at scale |
| **Dask** | parallel pandas/NumPy, task graphs | scale Python code on a cluster with familiar APIs |
| **Ray** (Ray Data) | distributed Python tasks/actors | ML pipelines, batch inference/embedding on GPUs, hyperparameter tuning |
| Apache Beam / Dataflow | unified batch + streaming model | Google Cloud pipelines |
| DuckDB / Polars | single machine, very fast | most datasets up to hundreds of GB: try these first |

Spark concepts: driver/executors, partitions, transformations (lazy) vs actions, **shuffles** (expensive: joins, groupBy), broadcast joins for small tables, data skew, caching, `explain()`. Rule: "single-node first" (DuckDB/Polars) until data or compute clearly exceed one machine.

## 9. Streaming: Kafka and delivery semantics

```mermaid
flowchart LR
    P1[Producer: app events] --> T[(Kafka topic<br/>partitions 0..N)]
    P2[Producer: CDC Debezium] --> T
    T --> G1[Consumer group A<br/>indexer]
    T --> G2[Consumer group B<br/>analytics sink]
    G1 --> V[(Vector DB)]
    G2 --> L[(Lake / warehouse)]
```
- **Topic** split into **partitions** (ordered logs); ordering guaranteed only within a partition (choose the key, e.g. `doc_id`, so updates to one entity stay ordered).
- **Consumer groups**: each partition is read by one consumer in a group; scale by adding partitions/consumers. Consumers commit **offsets**.
- Retention (time/size) allows replay; compacted topics keep the latest value per key.
- **Delivery semantics**: at-most-once (commit before processing: may lose), **at-least-once** (process then commit: may duplicate: the default; make processing idempotent), exactly-once (transactions within Kafka; end-to-end needs idempotent sinks).
- Schema registry (Avro/Protobuf/JSON Schema) for compatible evolution.
- Dead-letter topics for poison messages; back-pressure; consumer lag monitoring.
- Alternatives: Redis Streams (simpler), RabbitMQ (work queues, routing), AWS SQS/SNS/Kinesis, Google Pub/Sub, NATS. Stream processors: Flink, Kafka Streams, Spark Structured Streaming, Bytewax, Faust.

## 10. Pipelines for AI systems

| Pipeline | Steps | Key concerns |
|---|---|---|
| **RAG ingestion** | discover changed docs -> fetch -> parse/OCR -> clean -> PII redact -> chunk -> embed -> upsert vectors + keyword index -> publish index version -> eval | content hashing, deletes, ACLs, batching embeddings, rate limits, versioned indexes, blue/green swap |
| **Dataset building** | collect -> dedupe -> filter quality -> label/annotate -> split -> version -> data card | leakage, PII, licences, reproducibility |
| **Training / fine-tuning** | data snapshot -> train -> evaluate -> register model -> approval | GPU scheduling, checkpoints, experiment tracking |
| **Batch inference** | partition inputs -> run model (GPU batches) -> write outputs | throughput, retries per batch, cost |
| **Evaluation** | load golden set -> run system -> score (metrics, LLM judge) -> compare to baseline -> gate | determinism, caching LLM calls, versioning |
| **Feedback loop** | logs + user feedback -> triage -> new eval/training examples | privacy, sampling |

Embedding/LLM steps specifically: batch requests, respect rate limits (token buckets), retry with backoff on 429/5xx, cache by content hash, checkpoint progress (resume after failure without redoing finished batches), track cost per run.

## 11. Observability, lineage and operations

- **Run metadata**: start/end, duration, status per task, rows in/out/rejected, bytes, cost, code version, parameters.
- **Logs** per task with run id; **metrics** (duration, failures, freshness lag, rows processed) to Prometheus/Datadog; **alerts** on failures, SLA misses, freshness (data older than X), volume anomalies.
- **Lineage**: which inputs produced which outputs (OpenLineage/Marquez, Dagster assets, dbt docs, DataHub). Needed for debugging, impact analysis and compliance (deleting a user's data everywhere).
- **Runbooks** for common failures; on-call ownership; dashboards of pipeline health.
- **Secrets** from the orchestrator's secret backend or a vault, never in DAG code.
- **Cost**: right-size compute, avoid recomputation (incremental + caching), spot instances for batch, shut down idle clusters.

## 12. Testing pipelines

| Level | What | How |
|---|---|---|
| Unit | pure transform functions | pytest with small in-memory inputs/expected outputs |
| Contract/schema | outputs match schema and constraints | Pandera/pydantic/dbt tests |
| Integration | a task against real-ish services | Docker Compose/testcontainers (Postgres, MinIO, Redis) |
| DAG integrity | DAG imports, no cycles, expected tasks | Airflow `dag.test()`, `DagBag` import test; Dagster `materialize` in tests |
| End-to-end | small sample through the whole pipeline | fixtures with known outputs, compare snapshots |
| Data tests in production | quality checks on every run | WAP gates, monitoring |
Make tasks pure where possible (I/O at the edges), inject clients/paths, use a logical-date parameter instead of `now()`, keep sample datasets in `tests/data`.

## 13. Choosing tools

```mermaid
flowchart TD
    A[Need to run data jobs] --> B{Single script, no dependencies?}
    B -->|yes| CRON[cron / CI schedule / systemd timer]
    B -->|no| C{Mostly SQL transforms in a warehouse?}
    C -->|yes| DBT[dbt + scheduler]
    C -->|no| D{Data-asset centric, partitions, lineage?}
    D -->|yes| DAG[Dagster]
    D -->|no| E{Python-heavy dynamic flows, quick start?}
    E -->|yes| PF[Prefect]
    E -->|no| AF[Airflow: standard, many integrations]
    A --> F{Real-time events?}
    F -->|yes| K[Kafka / Redis Streams + consumers]
    A --> G{Data > one machine?}
    G -->|yes| SP[Spark / Ray / Dask]
    G -->|no| DD[DuckDB / Polars / pandas]
```

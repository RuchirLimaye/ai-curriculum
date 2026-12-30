# 04 - Pipelines and Orchestration: Solutions

Part B is implemented and asserted in [solutions_code.py](solutions_code.py).

## Part A
1. ELT loads raw data first and transforms inside the warehouse/lake, so raw data is kept; you can reprocess when logic changes, audit, and recover from bugs. Classic ETL often discards raw inputs.
2. When freshness of minutes/hours is acceptable (reports, nightly re-indexing, training sets): batch is simpler, cheaper, easier to test, retry and backfill.
3. A directed graph of tasks without cycles. Acyclic guarantees a valid execution order (topological sort) and termination; a cycle means no task in it can ever start.
4. The logical date identifies the data slice a run processes; execution time is when it actually runs. Backfills run today for past logical dates, so code must use the logical date to select data, or every backfill run processes "today".
5. Running a task more than once for the same input produces the same end state. Techniques: overwrite the output partition, upsert/MERGE by natural key, deterministic output paths, dedupe keys / idempotency keys, delete-then-insert in one transaction.
6. Results would depend on when the task runs, breaking reruns, retries and backfills; use the logical date parameter.
7. Filesystem: write to a temporary file/directory on the same filesystem, then `rename`/`os.replace` (atomic). Database: perform writes in one transaction (or load a staging table then swap/rename in a transaction).
8. Retry transient failures: timeouts, connection resets, 429 rate limits, 5xx, lock timeouts. Do not retry deterministic failures: validation errors, schema mismatches, bugs (they will fail again): send to dead-letter and alert.
9. Rows updated with timestamps at or before the stored watermark (clock skew, long transactions committing late) are skipped forever. Mitigate with an overlap window (re-read a margin before the watermark) plus dedupe/upsert, or use CDC.
10. Incremental pipelines see only new/changed items; a deleted source document produces no event unless you look for it, so its chunks stay in the index and keep being retrieved. Detect deletions (full listing diff, tombstones, CDC) and delete downstream vectors/chunks.
11. Change Data Capture streams inserts/updates/deletes from a database's log (e.g. Debezium on Postgres logical replication). Use it for near-real-time sync, capturing deletes, and avoiding expensive full scans.
12. Write results to a staging location, audit them with quality checks, publish (swap into place) only if checks pass, so consumers never see bad data.
13. Orchestrator metadata stores (Airflow XCom) are not built for large data; passing references keeps tasks decoupled, scalable and restartable; data stays in proper storage.
14. Airflow: the standard task-DAG scheduler with a huge integration ecosystem. Prefect: Pythonic flows/tasks with dynamic mapping, caching and easy local development. Dagster: data-asset-centric orchestration with partitions, lineage and asset checks.
15. Redistribution of data across executors by key (for joins, groupBy, distinct); it involves serialisation, disk and network I/O, so it is often the dominant cost and a source of skew.
16. Messages may be delivered more than once (e.g. after a crash before the offset commit), so consumers must be idempotent (upsert by key, dedupe table, idempotency keys).
17. Ordering is guaranteed within a partition; messages with the same key go to the same partition. Key by `doc_id` so all updates/deletes for a document are processed in order.
18. Run id, pipeline/task name, logical date/partition, status and attempt, start/end time, rows in/out/rejected, code version (git SHA), parameters, input and output references, cost, error message.
19. Import/integrity tests (DAG loads, no cycles, expected tasks and dependencies), unit tests for transform functions, run the DAG locally on sample data (`airflow dags test`, `dagster materialize` in tests), integration tests with Docker services, data quality checks.
20. Process in batches; after each successful batch record a checkpoint (batch index or completed ids) atomically; on restart skip completed batches; make upserts idempotent; also cache embeddings by content hash.

## Part B
See the code. Highlights:
- B1 uses Kahn's algorithm; nodes never reaching in-degree 0 are exactly those on/after a cycle and are reported.
- B4 keeps rows newer than `watermark - overlap` and the latest version per id (`a` is too old, `b`'s newest update wins, `d` is caught by the overlap).
- B7 writes the checkpoint **after** each batch succeeds (with an atomic write), so a crash at batch 3 resumes at batch 3; batches 0-2 are not reprocessed.

## Part C
1. Appending is not idempotent. Write the day's output to its own partition/file and overwrite it atomically (or upsert by key).
2. The task uses wall-clock time instead of the logical date. Use the run's logical date (`ds`, `context.partition_key`, or a `day` parameter).
3. One giant task with no checkpoints and no rate limiting. Split into batches (mapped tasks), throttle with a token bucket, retry 429 with backoff honouring `Retry-After`, checkpoint completed batches, cache embeddings by content hash.
4. Using the run time as watermark loses rows committed with older `updated_at` values during or after the previous run (and clock skew). Use the max `updated_at` actually seen, an overlap window with dedupe, or CDC.
5. The pipeline only processes additions/changes. Detect deletions (compare the full source listing with the index, CDC delete events, tombstones) and delete chunks/vectors; also periodically reconcile counts.
6. Top-level DAG code runs on every scheduler parse (every few seconds). Move I/O into tasks; keep DAG files cheap; use Variables/Connections lazily.
7. Processing is at-least-once. Make the DB write idempotent (upsert with a unique key such as the message id/offset), or store the processed offset in the same DB transaction as the data.

## Part D (outline)
```mermaid
flowchart LR
    L[list sources: SharePoint, Confluence, S3] --> DIFF[diff with state table<br/>new, changed by hash/etag, deleted]
    DIFF --> F[fetch changed]
    F --> P[parse / OCR]
    P --> PII[clean + PII redact]
    PII --> C[chunk]
    C --> E[embed: batched, cached, rate-limited]
    E --> U[upsert into new index version]
    DIFF --> DEL[delete removed docs from new version]
    U --> Q[quality + retrieval eval gate]
    DEL --> Q
    Q -->|pass| PUB[publish: switch alias to new version]
    Q -->|fail| ALERT[alert, keep old version]
```
1. As drawn above; fetch/parse/chunk/embed are mapped over batches of documents.
2. Per source keep `source_id -> (etag/last_modified, content_hash, deleted_at)` in Postgres; list all items daily (or use change APIs/webhooks); new/changed = differing etag or hash; deleted = previously known ids missing from the listing (with a grace period/confirmation).
3. Postgres tables: `source_state`, `documents/document_versions`, `ingestion_runs`, `embedding_cache` (or Redis), `index_versions(alias -> version)`; artefacts (parsed text, chunks) in object storage partitioned by run/day.
4. Batches of e.g. 256 chunks; embedding cache keyed by `sha256(model + text)` (only ~2% of docs change daily, so most chunks hit the cache); token-bucket limit below the provider quota; retry on 429/5xx; checkpoint per batch; cost tracked per run.
5. Blue/green: write into a new collection/index version (or copy-on-write for changed docs), run evaluation, then atomically switch an alias/pointer; keep the previous version for quick rollback.
6. Row counts reconcile (docs in = chunks produced/rejected), no empty chunks, chunk length distribution within bounds, all chunks have embeddings of the right dimension, PII scan below threshold, retrieval eval (recall@k on the golden set) not below the previous version minus tolerance.
7. Metrics: run duration, docs changed/deleted, chunks embedded, cache hit rate, cost per run, rejected/failed docs, freshness (age of newest indexed change), eval scores. Alerts: run failure, SLA miss, freshness older than 26 h, reject rate spike, eval regression, cost spike.

## Part E
1. `30 2 * * *`
2. At-least-once.
3. Software-defined assets.
4. Runs the pipeline for past logical dates/partitions (historical data).
5. A single machine with DuckDB/Polars handles surprisingly large data with far less complexity and cost than a cluster; scale out only when needed.

# 04 - Pipelines and Orchestration: Worksheet

Reference code: `solutions_code.py` (stdlib only).

## Part A: Concepts
1. ETL vs ELT: which keeps raw data and why does it matter?
2. When is batch better than streaming?
3. What is a DAG and why must it be acyclic?
4. Logical date vs execution time: why does the difference matter for backfills?
5. Define idempotency for a pipeline task; give three techniques.
6. Why should transforms avoid calling `now()`?
7. How do you make an output appear atomically on a filesystem? On a database?
8. Which errors should be retried and which should not?
9. Watermark-based incremental loading: what problem do late updates cause and how do you mitigate it?
10. Why do RAG pipelines need to handle deletes explicitly?
11. What is CDC and when would you use it?
12. What is write-audit-publish?
13. Why pass references (paths/ids) between tasks rather than data?
14. Airflow vs Prefect vs Dagster in one sentence each.
15. What is a Spark shuffle and why is it expensive?
16. At-least-once delivery: what does it imply for consumers?
17. How does Kafka preserve ordering, and what key would you choose for document updates?
18. What should a pipeline record for every run (name six fields)?
19. How do you test a DAG before deploying?
20. How would you make an embedding step resumable after a crash?

## Part B: Coding (Python, stdlib)
1. `topo_sort(graph)` for a dict `task -> set(dependencies)`; raise `ValueError` listing the cycle members if not a DAG.
2. `levels(graph)`: group tasks into layers that can run in parallel.
3. `retry(fn, attempts, base, retry_on, sleep)` with exponential backoff and jitter; only retries listed exceptions.
4. `incremental_ids(rows, watermark, overlap)`: given rows with `(id, updated_at)`, return rows newer than `watermark - overlap` and the new watermark; dedupe by keeping the latest `updated_at` per id.
5. `atomic_write(path, data)`: write to a temp file in the same directory and `os.replace` it.
6. `fingerprint(code_version, params, upstream_fps)`: stable hash used to skip unchanged tasks.
7. `batch(iterable, size)` generator plus `process_with_checkpoint(items, batch_size, process_fn, checkpoint_path)` that resumes from the last completed batch after a simulated crash.
8. `reconcile(rows_in, rows_out, rejects)` returning a dict and raising if the counts do not add up.

## Part C: Debug these
1. A daily task appends to `output.csv`; after a retry the dashboard shows doubled numbers.
2. A DAG computes "yesterday's" data with `date.today() - 1`; a backfill for last month produces 30 copies of the same day.
3. An embedding job processes 1M chunks in one task; it fails at 97% due to a 429 and restarts from zero.
4. An incremental load uses `WHERE updated_at > last_run_time`; some updates are never processed.
5. Documents deleted at the source still appear in RAG answers.
6. Airflow scheduler is slow; DAG files make HTTP calls at import time.
7. A Kafka consumer crashes after writing to the DB but before committing the offset; on restart, rows are duplicated.

## Part D: Design
Design the RAG ingestion pipeline for a company knowledge base (SharePoint + Confluence + S3 PDFs, 200k documents, daily changes ~2%):
1. Draw the DAG (tasks and dependencies).
2. How do you detect changes and deletions?
3. Where is state stored (hashes, watermarks, index versions)?
4. How do you make embedding resumable, rate-limited and cost-efficient?
5. How do you publish a new index without downtime and roll back?
6. Which quality checks gate publishing?
7. Which metrics and alerts do you set?

## Part E: Quick quiz
1. Cron for "every day at 02:30"?
2. Which delivery semantics is Kafka's practical default?
3. Which Dagster concept is data-first?
4. What does a backfill do?
5. One sentence: why "single-node first"?

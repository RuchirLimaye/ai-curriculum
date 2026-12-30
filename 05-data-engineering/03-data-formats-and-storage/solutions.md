# 03 - Data Formats and Storage: Solutions

Part B is implemented in [solutions_code.py](solutions_code.py) (all assertions pass). Sample run on 1M rows: CSV 60 MB, JSONL 110 MB, Parquet snappy 16 MB, Parquet zstd 12 MB.

## Part A
1. Row storage keeps each record together: ideal for OLTP (insert/update/read one record). Columnar keeps each column together: analytics touch few columns over many rows, so they read less and vectorise better.
2. Values in one column share type and distribution (often repeated or sorted), enabling dictionary/RLE/delta encodings plus general compression.
3. No types (everything re-parsed and guessed: leading zeros, dates, NULLs), slow parsing and large size, quoting/escaping/encoding issues, no schema, cannot read only some columns, no statistics for skipping.
4. Each line is an independent record: streamable, appendable, splittable for parallel processing, and a corrupt line affects only itself; a single JSON array must be parsed completely.
5. A file is split horizontally into row groups; each row group has one column chunk per column; chunks are split into pages (unit of encoding/compression); the footer holds the schema and per-chunk metadata/statistics so readers can plan which bytes to read.
6. The reader uses min/max statistics (and partition values) to skip row groups/files that cannot satisfy the filter. Effective when data is sorted/clustered by the filter column so ranges are narrow.
7. Reading only the columns a query needs; in Parquet each column chunk is stored separately, so others are never read or decoded.
8. Low-cardinality columns (status, country, category): each distinct value is stored once and rows store small integer codes.
9. A standard columnar in-memory format. Libraries that speak Arrow can share buffers without converting or copying, so moving data between DuckDB, Polars, pandas and Spark is nearly free.
10. DuckDB vs Postgres: analytical scans/aggregations over large files, embedded, no server, no concurrent OLTP workload. DuckDB vs pandas: data bigger than memory, SQL convenience, faster multi-threaded aggregation, querying Parquet/CSV in place.
11. Directory names encode column values (`day=2025-03-14/`); engines skip directories that do not match filters. Choose columns that are frequently filtered with moderate cardinality (date, region), giving files of reasonable size.
12. Too many small files cause slow listing, per-file overhead, many S3 requests and poor compression. Fix: compaction, larger batches, fewer partition levels, write buffering, table-format optimize jobs.
13. To reprocess when logic changes or bugs are found, to audit what was received, and to recover from bad transformations.
14. ACID commits with a transaction log, concurrent writers, time travel/snapshots, schema evolution, row-level updates/deletes (MERGE), compaction and partition evolution.
15. Objects are immutable whole blobs (no in-place modification). Pipelines write new objects (new files per batch/partition), then compact; or use table formats/streams that manage many files.
16. A time-limited signed URL granting permission for one operation on one object; clients upload directly to storage without credentials and without passing large files through your API servers.
17. Unpickling can execute arbitrary code embedded in the file. Use safetensors for weights (and Parquet/JSON for data).
18. Snappy: very fast, moderate ratio (default). Zstd: fast with better ratio, tunable (good default). Gzip: slow, good ratio, maximum compatibility.
19. Cross-region/Internet egress, huge numbers of small PUT/GET/LIST requests, forgotten data in expensive storage classes or incomplete multipart uploads, versioning keeping all old versions.
20. Parquet (or Lance/Zarr/npy shards) with `chunk_id` + fixed-size list column, partitioned by model/version, in object storage. Size: $5\times10^7 \times 768 \times 4 \approx 154$ GB (float32), about 77 GB in float16.

## Part B notes
- B3: `pq.ParquetFile(path).metadata.row_group(0).column(i).statistics` exposes `min`, `max`, `null_count`.
- B4: the solution counts row groups whose `[min, max]` range for `user_id` contains 42: **1 of 10** when sorted versus **10 of 10** unsorted. That is exactly the work predicate pushdown saves.
- B8: `pd.read_csv` infers `int64` and drops leading zeros unless `dtype={"code": str}`; Parquet stores the string type.
- B9: Parquet stores embeddings as `FixedSizeList<float32>[384]`; `.npy` can be memory-mapped (`mmap_mode="r"`).
- Timing comparisons are printed rather than asserted: on fast machines small files are cached and timings are noisy. Compare bytes decoded (`table.nbytes`) or use bigger data.

## Part C
1. Appending new files for a rerun duplicates rows. Make writes idempotent: overwrite the whole partition (delete/replace `day=...` atomically: write to a temp prefix then swap), use deterministic file names, or MERGE with a table format.
2. Hive partitioning was not enabled (`hive_partitioning=true`) or the filter is on a column that is not a partition key, or it applies a function to the partition value; then the engine cannot prune paths.
3. High-cardinality partitioning creates tiny files. Re-partition by date (and bucket/sort by `user_id` within files), compact files, use Iceberg bucketing.
4. Timestamps were written without timezone (naive local time) and interpreted as UTC (or vice versa). Store timezone-aware UTC timestamps; convert for display only.
5. Read in chunks (`chunksize=`) and aggregate incrementally; query it with DuckDB/Polars lazily (out-of-core); convert once to Parquet and read only needed columns; specify dtypes (category, smaller ints).
6. Pickle can execute arbitrary code (security) and breaks across library versions. Ask for Parquet/JSONL (data) or safetensors (tensors) with a schema description.

## Part D (outline)
| Asset | Format / store | Layout | Retention / access / versioning |
|---|---|---|---|
| Uploaded documents | original bytes in object storage via presigned PUT | `raw/tenant=<t>/doc=<id>/v=<n>/original.pdf` | per-tenant IAM prefixes, encryption, versioning on, delete on user request |
| Parsed text | Markdown/JSON in object storage | `parsed/tenant=<t>/doc=<id>/v=<n>/doc.md` + metadata JSON | regenerated when parser version changes; parser version recorded |
| Chunks | Parquet (offline) + Postgres table (serving metadata) | `chunks/tenant=<t>/day=<ingest-day>/...parquet` | linked to document version and chunker version |
| Embeddings | vector DB (serving) + Parquet FixedSizeList (offline) | partitioned by `model=<name>/` | re-embedding = new model partition; old kept until cutover |
| Eval sets | JSONL in Git/DVC (small) or versioned table | `eval/<name>/v<k>.jsonl` | immutable versions, data card, restricted if containing PII |
| LLM call logs | Parquet partitioned by day | `logs/llm_calls/day=YYYY-MM-DD/` | retention limit (e.g. 90 days), PII redacted, analytics with DuckDB |

## Part E
1. Snappy.
2. `read_json_auto` (or `read_ndjson`).
3. Parses `key=value` directory names into columns usable for filtering and pruning.
4. safetensors.
5. $10^6 \times 768 \times 4 \approx 3.07$ GB.

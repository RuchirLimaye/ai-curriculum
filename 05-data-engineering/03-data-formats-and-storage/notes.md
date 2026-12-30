# 03 - Data Formats and Storage: Notes

Goal: choose the right file format and storage layer, understand columnar formats and why they are fast, query files directly with DuckDB, organise a data lake (partitioning, lakehouse tables), and work with object storage (S3/MinIO) safely.

## Contents
1. Row vs columnar, text vs binary
2. Formats: CSV, JSON/JSONL, Parquet, Arrow, Avro, ORC, others
3. Parquet in depth
4. Apache Arrow: the in-memory standard
5. DuckDB: SQL on files
6. Polars (and pandas) with Parquet/Arrow
7. Data lake layout: zones, partitioning, small files
8. Lakehouse table formats: Delta Lake, Apache Iceberg, Hudi
9. Object storage: S3, GCS, Azure Blob, MinIO
10. Storage for AI workloads: datasets, embeddings, models, images
11. Compression, encoding and serialization
12. Choosing: a decision guide

---

## 1. Row vs columnar, text vs binary

```mermaid
flowchart LR
    subgraph Row[Row layout: CSV, JSON, Avro, OLTP DBs]
        R1[id1, name1, price1] --> R2[id2, name2, price2] --> R3[id3, name3, price3]
    end
    subgraph Col[Columnar layout: Parquet, ORC, Arrow, DuckDB]
        C1[id1, id2, id3] --> C2[name1, name2, name3] --> C3[price1, price2, price3]
    end
```
- **Row-oriented**: whole records stored together; great for writing/reading single records (transactions, streaming events).
- **Column-oriented**: values of each column stored together; analytics reads only needed columns (**column pruning**), similar values compress far better, and vectorised CPU execution works on contiguous arrays.
- **Text** (CSV/JSON): human-readable, universal, but slow to parse, large, and ambiguous types (is `"01"` a string or 1? dates? NULL vs empty?).
- **Binary** (Parquet/Arrow/Avro): typed schema, compact, fast, not human-readable.

## 2. Formats

| Format | Layout | Schema | Strengths | Weaknesses | Use |
|---|---|---|---|---|---|
| CSV | row, text | none | universal, Excel | types, escaping, encoding, slow, large | small exchange, exports |
| JSON | row, text, nested | none (JSON Schema optional) | APIs, nested data | verbose, one big array is hard to stream | configs, API payloads |
| **JSONL / NDJSON** | one JSON object per line | none | streamable, appendable, splittable | verbose | logs, LLM datasets (SFT/eval), batch API inputs |
| **Parquet** | columnar, binary | embedded, typed, nested | compression, column pruning, predicate pushdown, universal in analytics | not for row-by-row updates | analytics, data lakes, ML datasets |
| **Arrow / Feather / IPC** | columnar, in-memory format | typed | zero-copy between libraries/processes, very fast | not designed for long-term compact storage | interchange, caching, Flight RPC |
| Avro | row, binary | embedded, evolution rules | streaming (Kafka), schema evolution | not columnar | event streams |
| ORC | columnar | typed | Hive ecosystem | less common outside Hadoop | legacy lakes |
| Protobuf | row, binary | `.proto` | compact messages, gRPC | needs schema to read | RPC, services |
| MessagePack/CBOR | row, binary JSON-like | none | compact JSON alternative | less tooling | caches |
| HDF5 / Zarr | chunked n-d arrays | typed | large arrays, partial reads (Zarr is cloud-native) | not tabular | scientific data, embeddings |
| NumPy `.npy` | dense array | dtype + shape | trivial, mmap-able | single array | embeddings, features |
| safetensors | tensors | header | safe (no code execution), mmap | tensors only | model weights (never use pickle from untrusted sources) |
| WebDataset / TFRecord | sharded tar/records | per-sample | streaming large image/audio datasets | tooling-specific | vision training |
| Lance | columnar for ML | typed | fast random access, vectors, versioning | newer | multimodal/vector datasets |

**JSONL** is the lingua franca of LLM data:
```json
{"messages": [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}]}
{"messages": [{"role": "user", "content": "2+2?"}, {"role": "assistant", "content": "4"}]}
```

## 3. Parquet in depth

```mermaid
flowchart TB
    F[Parquet file] --> RG1[Row group 1<br/>~128 MB / ~1M rows]
    F --> RG2[Row group 2]
    F --> FT[Footer: schema + row-group metadata<br/>min/max stats per column chunk]
    RG1 --> CC1[Column chunk: id] --> P1[Pages: encoded + compressed values]
    RG1 --> CC2[Column chunk: price]
    RG1 --> CC3[Column chunk: category]
```
- **Row groups** split the file horizontally; each contains a **column chunk** per column, split into **pages**.
- **Footer** stores the schema and statistics (min, max, null count) per column chunk. Readers use them to skip row groups that cannot match a filter: **predicate pushdown**. Sorting/clustering data by commonly filtered columns makes statistics tighter and skipping more effective.
- **Encodings**: dictionary (low-cardinality strings like `category` become small integers), run-length (repeated values), delta (sorted timestamps/ids), bit-packing; then **compression** (Snappy fast, Zstd better ratio, Gzip slow, LZ4).
- **Types**: physical (INT32, INT64, DOUBLE, BYTE_ARRAY...) + logical (STRING, DATE, TIMESTAMP with unit/timezone, DECIMAL, LIST, MAP, STRUCT). Nested data supported (Dremel encoding).
- **Schema evolution**: adding nullable columns is safe; renaming/type changes need care (table formats manage this).
- **Immutable files**: updates mean rewriting files; append = new files. Table formats (section 8) add transactions on top.
- Good practice: files of ~100 MB-1 GB, row groups ~128 MB, Zstd or Snappy, write sorted by filter columns, avoid thousands of tiny files.

```python
import pyarrow as pa, pyarrow.parquet as pq
table = pa.table({"id": [1, 2], "category": ["a", "b"], "price": [9.5, 3.0]})
pq.write_table(table, "items.parquet", compression="zstd", row_group_size=100_000)
pq.read_table("items.parquet", columns=["id", "price"], filters=[("price", ">", 5)])
pq.ParquetFile("items.parquet").metadata.row_group(0).column(2).statistics   # min/max
```

## 4. Apache Arrow

- A **language-independent columnar in-memory format**: pandas (with Arrow dtypes), Polars, DuckDB, Spark, Hugging Face `datasets` and many others use or exchange Arrow buffers **without copying or serialising**.
- `pyarrow.Table`, `RecordBatch`, `Schema`, `compute` functions; `pyarrow.dataset` reads many files/partitions lazily (with filters).
- Arrow IPC/Feather files = Arrow memory written to disk (fast to load, larger than Parquet). **Arrow Flight**: high-throughput RPC for Arrow data.
- `datasets` (Hugging Face) stores data as memory-mapped Arrow, which is why it handles datasets larger than RAM.

## 5. DuckDB: SQL on files

An embedded (in-process) analytical database: columnar, vectorised, parallel, out-of-core. Think "SQLite for analytics".
```python
import duckdb
duckdb.sql("SELECT category, AVG(price) FROM 'data/*.parquet' GROUP BY 1 ORDER BY 2 DESC").show()
duckdb.sql("SELECT * FROM read_csv('raw.csv', header=true) LIMIT 5")
duckdb.sql("SELECT * FROM read_json_auto('events.jsonl')")
duckdb.sql("COPY (SELECT * FROM 'raw.csv') TO 'out.parquet' (FORMAT parquet, COMPRESSION zstd)")
duckdb.sql("COPY tbl TO 'lake' (FORMAT parquet, PARTITION_BY (year, month))")
df = duckdb.sql("SELECT * FROM df_in_memory WHERE x > 3").df()       # queries pandas/Polars/Arrow objects directly
con = duckdb.connect("analytics.duckdb")                               # persistent database file
```
- Reads CSV/JSON/Parquet locally or from S3/HTTP (`httpfs` extension), with **hive partitioning** (`read_parquet('lake/**/*.parquet', hive_partitioning=true)`), projection and filter pushdown.
- `EXPLAIN ANALYZE` shows the plan; `SUMMARIZE tbl` gives quick column stats.
- Great for: EDA on big files, building eval/feature datasets, log analysis, local ETL, tests for SQL pipelines. Not for: many concurrent writers (single-writer).
- MotherDuck = hosted DuckDB.

## 6. Polars (and pandas) with Parquet/Arrow

```python
import polars as pl
lf = pl.scan_parquet("lake/**/*.parquet")                 # lazy: builds a query plan
out = (lf.filter(pl.col("event") == "purchase")
         .group_by("country").agg(pl.col("amount").sum().alias("revenue"))
         .sort("revenue", descending=True)
         .collect())                                        # optimised, parallel execution
pd.read_parquet("x.parquet", columns=["a", "b"], filters=[("a", ">", 3)], dtype_backend="pyarrow")
```
Lazy evaluation enables predicate/projection pushdown and query optimisation; Polars is multi-threaded and memory-efficient; pandas with the pyarrow backend is much faster and lighter than with object dtypes.

## 7. Data lake layout: zones, partitioning, small files

```mermaid
flowchart LR
    S[Sources: apps, APIs, files, DBs] --> RAW[raw / bronze<br/>immutable, as received]
    RAW --> CLEAN[clean / silver<br/>typed, deduped, validated, Parquet]
    CLEAN --> GOLD[curated / gold<br/>aggregates, features, eval sets]
    GOLD --> USE[BI, ML training, RAG indexes]
```
- **Medallion** zones (bronze/silver/gold): keep raw data immutable so you can reprocess when logic changes.
- **Hive-style partitioning**: `events/year=2025/month=03/day=14/part-0.parquet`. Engines skip partitions that do not match the filter (**partition pruning**).
- Partition by columns you filter on and with **moderate cardinality** (date, region). Never by high-cardinality columns (user_id): millions of tiny directories/files.
- **Small-files problem**: many tiny files (from streaming or over-partitioning) make listing and reading slow (metadata overhead per file, request costs on S3). Fix with compaction jobs (rewrite into larger files), batching writes, fewer partition levels.
- **Idempotent writes**: write to a temp location then rename/commit, or overwrite whole partitions (`overwrite partition day=2025-03-14`), so reruns do not duplicate data.
- **Naming conventions**: lowercase, snake_case columns, explicit units (`price_usd`, `latency_ms`), UTC timestamps.
- **Data catalog**: track datasets, schemas, owners, lineage (AWS Glue, Unity Catalog, Hive Metastore, DataHub, OpenMetadata).

## 8. Lakehouse table formats

Plain Parquet folders lack transactions: concurrent writers can corrupt, deletes need full rewrites, there is no history. **Table formats** add a transaction log/metadata layer over Parquet files:

| Feature | Delta Lake | Apache Iceberg | Apache Hudi |
|---|---|---|---|
| ACID commits | yes | yes | yes |
| Time travel (query old versions) | yes | yes (snapshots) | yes |
| Schema evolution | yes | yes (rich) | yes |
| Partition evolution / hidden partitioning | limited | yes | limited |
| Upserts / deletes (MERGE) | yes | yes | yes (strong for CDC) |
| Ecosystem | Databricks, Spark, delta-rs, DuckDB | Spark, Trino, Flink, Snowflake, DuckDB, PyIceberg | Spark, Flink |

Use them when multiple jobs write to the same tables, you need updates/deletes (GDPR erasure!), audit/time travel, or reproducible training sets ("train on table version 42").

## 9. Object storage: S3, GCS, Azure Blob, MinIO

- **Objects** (bytes + metadata) in **buckets**, addressed by **keys** (`s3://bucket/path/to/file.parquet`); "folders" are just key prefixes. Virtually unlimited capacity, high durability (11 nines), pay per GB-month + requests + egress.
- Strong read-after-write consistency on S3 today; **no in-place updates or appends** (write a new object); listing is slow and paginated.
- **MinIO**: S3-compatible server for local development and on-prem.
- Operations: `PUT`, `GET` (with byte ranges: Parquet readers fetch footers and column chunks only), `LIST`, `DELETE`, multipart upload for large files, **presigned URLs** (time-limited upload/download links without sharing credentials: ideal for user document uploads in RAG apps).
- **Storage classes / lifecycle rules**: move old raw data to cheaper tiers (Infrequent Access, Glacier), expire temporary objects.
- **Versioning** and **object lock** protect against accidental deletes/ransomware.
- **Security**: block public access; least-privilege IAM policies per prefix; encryption at rest (SSE-S3/KMS) and in transit; no long-lived keys in code (use roles/workload identity); audit logs; bucket policies denying non-TLS.
- **Cost traps**: egress between regions/clouds, millions of small requests, LIST-heavy jobs, forgotten multipart uploads.

```python
import boto3
s3 = boto3.client("s3", endpoint_url="http://localhost:9000")   # omit endpoint_url for AWS
s3.upload_file("a.parquet", "lake", "clean/events/day=2025-03-14/a.parquet")
url = s3.generate_presigned_url("put_object", Params={"Bucket": "uploads", "Key": "u42/doc.pdf"}, ExpiresIn=900)
```
`fsspec`/`s3fs`, `pyarrow.fs.S3FileSystem`, DuckDB `httpfs`, Polars and pandas all read `s3://` paths directly.

## 10. Storage for AI workloads

| Asset | Recommended storage | Notes |
|---|---|---|
| raw documents (PDF, HTML, images) | object storage, original bytes + metadata sidecar | keep originals for re-parsing |
| parsed text / chunks | Parquet or JSONL (+ DB for serving metadata) | include doc id, version, hash, offsets |
| embeddings | vector DB for serving; Parquet/NumPy/Lance for offline | record model name + dimension + normalisation |
| training/eval datasets | JSONL or Parquet, versioned (DVC/lakeFS/table format) | data cards, splits saved explicitly |
| images/audio for training | object storage shards (WebDataset tar, Parquet with bytes) | stream instead of millions of small files |
| model weights | safetensors in object storage / model registry / HF Hub | checksums, versions |
| logs/traces/LLM calls | Parquet partitioned by day, or a warehouse | cost and quality analytics with DuckDB |

Rules: never mutate raw data; version derived data; store **lineage** (which code + inputs produced this file); keep PII out of broadly accessible zones.

## 11. Compression, encoding and serialization

| Codec | Speed | Ratio | Use |
|---|---|---|---|
| Snappy | very fast | medium | Parquet default, hot data |
| Zstd | fast | high (tunable levels) | best general choice |
| Gzip | slow | high | compatibility |
| LZ4 | fastest | lower | real-time |
| Brotli | slow write | high | web assets |
- Compression works best on columnar, sorted, low-entropy data. Already-compressed data (JPEG, MP4, zip) does not compress further.
- Text encodings: always UTF-8; specify explicitly when reading CSV.
- **Never `pickle` for interchange** (version-fragile; executes code on load). Use Parquet/JSON/safetensors/npz.
- Timestamps: store UTC with explicit unit (ms/us/ns); be careful with pandas nanosecond limits and timezone-naive values.

## 12. Choosing: a decision guide

```mermaid
flowchart TD
    A[What is the data?] --> B{Tabular, analytics, ML features?}
    B -->|yes| P[Parquet + DuckDB/Polars<br/>table format if many writers/updates]
    B -->|no| C{Records/events streamed or appended?}
    C -->|LLM datasets, logs| J[JSONL, later compacted to Parquet]
    C -->|Kafka events| AV[Avro / Protobuf with schema registry]
    C -->|no| D{Dense numeric arrays?}
    D -->|embeddings, tensors| N[npy / safetensors / Zarr / Lance]
    D -->|no| E{Binary files: PDFs, images, audio?}
    E -->|yes| O[Object storage + metadata table<br/>WebDataset shards for training]
```

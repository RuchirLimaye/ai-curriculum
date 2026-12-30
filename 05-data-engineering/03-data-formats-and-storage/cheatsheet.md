# 03 - Data Formats and Storage: Cheatsheet

## Format picker
| Situation | Format |
|---|---|
| analytics / ML tables | Parquet (zstd or snappy) |
| LLM datasets, logs, streaming appends | JSONL |
| exchange in memory between libraries | Arrow |
| Kafka events with evolving schema | Avro / Protobuf |
| embeddings offline | .npy / Parquet list<float32> / Lance |
| model weights | safetensors |
| raw documents/images | object storage (original bytes) |
| small human-edited table | CSV (UTF-8, header) |

## pyarrow
```python
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.dataset as ds
t = pa.table({"a": [1, 2], "b": ["x", "y"]})        t.schema  t.num_rows  t.to_pandas()  pa.Table.from_pandas(df)
pq.write_table(t, "f.parquet", compression="zstd", row_group_size=100_000)
pq.read_table("f.parquet", columns=["a"], filters=[("a", ">", 1)])
pq.ParquetFile("f.parquet").metadata          # row groups, stats
pq.write_to_dataset(t, "lake", partition_cols=["day"])
ds.dataset("lake", format="parquet", partitioning="hive").to_table(filter=ds.field("day") == "2025-03-14")
```

## DuckDB
```sql
SELECT * FROM 'f.parquet' LIMIT 5;
SELECT * FROM read_parquet('lake/**/*.parquet', hive_partitioning = true) WHERE day = '2025-03-14';
SELECT * FROM read_csv('f.csv', header = true);        SELECT * FROM read_json_auto('f.jsonl');
DESCRIBE SELECT * FROM 'f.parquet';   SUMMARIZE SELECT * FROM 'f.parquet';
COPY (SELECT ...) TO 'out.parquet' (FORMAT parquet, COMPRESSION zstd);
COPY tbl TO 'lake' (FORMAT parquet, PARTITION_BY (day), OVERWRITE_OR_IGNORE);
EXPLAIN ANALYZE SELECT ...;
INSTALL httpfs; LOAD httpfs; SELECT * FROM 's3://bucket/path/*.parquet';
```
```python
duckdb.sql("SELECT ... FROM df").df()      con = duckdb.connect("x.duckdb")      con.execute(sql, [param]).fetchall()
```

## Polars
```python
pl.scan_parquet("lake/**/*.parquet").filter(pl.col("x") > 1).group_by("k").agg(pl.col("v").sum()).collect()
pl.read_csv("f.csv")  df.write_parquet("f.parquet")  pl.read_ndjson("f.jsonl")
```

## pandas
```python
pd.read_parquet(p, columns=[...], filters=[...], dtype_backend="pyarrow")   df.to_parquet(p, index=False)
pd.read_json(p, lines=True)   df.to_json(p, orient="records", lines=True, force_ascii=False)
```

## Lake layout
```
raw/source=app/day=2025-03-14/events-0001.jsonl.gz     (immutable)
clean/events/day=2025-03-14/part-0.parquet             (typed, deduped)
gold/daily_metrics/day=2025-03-14/part-0.parquet       (aggregates)
```
Partition by date (and maybe region). Target files 100 MB-1 GB. Compact small files. Overwrite whole partitions for idempotent reruns.

## Parquet speed checklist
Read only needed columns; filter on partition columns; sort by common filter columns before writing; reasonable row-group size; zstd; avoid many tiny files; use lazy scans (DuckDB/Polars/pyarrow.dataset).

## Object storage (S3 / MinIO)
```bash
aws s3 ls s3://bucket/prefix/   aws s3 cp f s3://bucket/k   aws s3 sync dir s3://bucket/prefix
mc alias set local http://localhost:9000 user pass   mc ls local/bucket          # MinIO client
```
```python
s3 = boto3.client("s3", endpoint_url=...); s3.upload_file(f, b, k); s3.download_file(b, k, f)
s3.generate_presigned_url("put_object", Params={"Bucket": b, "Key": k}, ExpiresIn=900)
```
Security: block public access, least-privilege per prefix, encryption, roles not keys, versioning, lifecycle rules.

## Table formats
Delta / Iceberg / Hudi = Parquet + transaction log: ACID, time travel, schema evolution, MERGE/DELETE. Use when many writers, updates/deletes, audits, reproducible training snapshots.

## Codecs
Snappy (fast) | Zstd (best default) | Gzip (compat) | LZ4 (fastest). Already-compressed media does not shrink.

## Never
Pickle for interchange; float for money; local times without zone; CSV for big analytics; millions of tiny files; mutate raw data.

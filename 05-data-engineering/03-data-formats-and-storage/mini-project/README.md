# DMP3 - minilake: LLM Call Logs from Raw JSONL to a Partitioned Parquet Lake

**Module:** 02-data / 03 Data formats and storage | **Needs:** Python 3.10+, `numpy pyarrow duckdb pytest`

## Goal
Build a small but realistic data lake for the most common AI-platform dataset: **LLM call logs** (tenant, model, tokens, latency, cache hits, cost). Raw gzip JSONL lands in an immutable bronze zone; a typed, validated, deduplicated silver table is written as zstd Parquet partitioned by day with idempotent, atomic partition rebuilds; a gold table of daily metrics is produced with DuckDB SQL; and a benchmark shows why Parquet beats CSV.

## Files
| File | Purpose |
|---|---|
| `lake.py` | `generate_raw`, `clean_records`, `build_silver_day`, `build_gold`, `build`, `query`, `bench`, CLI |
| `tests/test_lake.py` | 9 tests: validation/reject accounting, cost rules, schema, partitioning, uniqueness, idempotent rebuild + late data, gold = silver, partition pruning, bench, CLI |

## Run
```bash
cd mini-project
pip install numpy pyarrow duckdb pytest
python lake.py generate --days 3 --per-day 50000
python lake.py build
python lake.py report
python lake.py bench
pytest
```
Sample output:
```
2025-03-10 {'rows': 49816, 'bad_json': 0, 'missing_field': 94, 'bad_type': 90, 'duplicate': 481}
cost by tenant (USD): ('acme', 126.62) ('globex', 63.82) ...
p95 latency by model (ms): ('large-model', 1894.0) ('small-model', 708.0)
csv: 0.0600 s   parquet: 0.0036 s   csv_mb: 16.0   parquet_mb: 2.6
```

## Layout produced
```
lake/
  bronze/day=2025-03-10/events-<id>.jsonl.gz          raw, immutable, as received (may contain junk and duplicates)
  silver/llm_calls/day=2025-03-10/part-0.parquet       typed, validated, deduplicated, zstd, sorted by tenant+ts
  gold/daily_tenant_metrics.parquet                    requests, error rate, cache hit rate, tokens, cost, p50/p95 latency
  bench/llm_calls.csv                                  same silver data as CSV for comparison
```

## How it works

```mermaid
flowchart LR
    G[generate_raw<br/>gzip JSONL + planted problems] --> B[(bronze day=...)]
    B --> C[clean_records<br/>parse, validate, normalise,<br/>dedupe, compute cost]
    C --> R[reject report per reason]
    C --> W[write staging dir<br/>zstd Parquet, explicit schema]
    W --> S[atomic swap into<br/>silver/llm_calls/day=...]
    S --> GOLD[build_gold: DuckDB<br/>COPY aggregate TO parquet]
    S --> Q[query: views silver/gold]
    GOLD --> Q
```

### Bronze: keep what arrived
`generate_raw` simulates an at-least-once log shipper: about 1% duplicated lines, 0.2% type errors (`"prompt_tokens": "n/a"`), 0.2% missing fields, 0.2% messy tenant values (`" ACME "`). Raw files are never modified, so silver can always be rebuilt with new logic.

### Silver: typed, validated, deduplicated
- `clean_records` checks required fields, coerces types (`int`, `float`, `datetime.fromisoformat`), normalises tenant (`strip().lower()`), drops duplicate `request_id`s, and computes `cost_usd` from a price table (cache hits cost 0).
- Every raw line is accounted for: `rows + rejects == raw lines` (`test_build_silver_accounts_for_every_raw_line`). Silent data loss is the most common pipeline bug.
- **Explicit Arrow schema** (`SILVER_SCHEMA`): timezone-aware millisecond timestamps, `int32`/`float32` where precision allows, **dictionary-encoded** strings for low-cardinality columns (tenant/model/status).
- Rows are sorted by `(tenant, ts)` before writing: tighter min/max statistics per row group and better compression.

### Idempotent, atomic partition rebuild
`build_silver_day` always rebuilds the **whole day** from all bronze files of that day:
1. write the new Parquet into a hidden staging directory;
2. rename the current partition away, rename staging into place (a near-atomic swap on one filesystem);
3. delete the old directory.
Rerunning gives the same row count; a late-arriving raw file for an existing day is included on the next build; readers never see a half-written partition (`test_rebuild_is_idempotent_and_picks_up_new_raw_files`). On S3 the same idea is "write to a new prefix, then switch a pointer", which table formats (Delta/Iceberg) implement with transaction logs.

### Gold with DuckDB
`build_gold` runs one SQL statement over `read_parquet('silver/**/*.parquet', hive_partitioning = true)` (the `day` column comes from directory names) and `COPY ... TO 'gold.parquet'`. It computes error rate and cache-hit rate with conditional averages and latency percentiles with `quantile_cont`. A test checks gold totals equal silver totals (reconciliation).

### Benchmark
The same aggregate runs on the CSV copy and on Parquet. Parquet is about 6x smaller and much faster here because DuckDB reads only `tenant`, `model`, `cost_usd`, uses typed binary data instead of parsing text, and decodes dictionary-encoded strings cheaply.

## Tasks
Core:
1. Run the full flow; open silver with DuckDB (`duckdb -c "SUMMARIZE SELECT * FROM 'lake/silver/llm_calls/**/*.parquet'"` or Python) and inspect row-group statistics with `pyarrow.parquet.ParquetFile(...).metadata`.
2. Add a `rejects/day=.../rejects.jsonl` output with the raw line and the reason, so bad records can be inspected (dead-letter store).
3. Add a gold table `hourly_model_load` (requests per hour per model) and a test reconciling it with silver.
4. Generate 20 days, then write a `compact` command that merges silver days of a month into `month=YYYY-MM` files; compare query speed and file counts.

Extensions (pick 2):
- **MinIO/S3**: write bronze/silver to `s3://` via `pyarrow.fs.S3FileSystem` or DuckDB `httpfs` against a local MinIO container.
- **Delta Lake**: write silver with `deltalake` (delta-rs) and use `MERGE` for late data; try time travel to a previous version.
- **Polars** version of `build_silver_day` using `pl.read_ndjson` with schema overrides; compare speed.
- **Schema evolution**: add an optional `user_id` field to new raw data; keep old partitions readable (`union_by_name=true` in DuckDB).
- **Budget alerts**: query gold daily and print tenants whose cost grew more than 50% day over day.
- **Data contract**: express the silver schema as a pydantic model or JSON Schema and validate raw records with it.

## Acceptance checklist
- [ ] 9 tests pass, plus tests for your additions
- [ ] You can explain why bronze is immutable and how silver is rebuilt idempotently
- [ ] You can explain each choice in `SILVER_SCHEMA` (timezone, int32, dictionary)
- [ ] You can explain why the Parquet query is faster and smaller than CSV
- [ ] You can reconcile gold with silver and silver with bronze

## Troubleshooting
| Problem | Fix |
|---|---|
| `day` column missing in queries | add `hive_partitioning = true` to `read_parquet` |
| Duplicates after rerun | you appended a file instead of rebuilding the partition |
| Timezone surprises | keep `timestamp(ms, tz=UTC)` in the schema; convert only for display |
| `Relations no longer have fetchone()` (DuckDB 2.x) | use `con.execute(sql).fetchone()` instead of `duckdb.sql(sql).fetchone()` |

# 05 - Data Engineering

Eight modules covering relational & NoSQL databases, columnar storage & lakehouses, pipelines, document processing, dataset quality, distributed data processing, and streaming systems.

Prerequisites: [01-foundations](../01-foundations/README.md).

## Modules

| # | Module | Core Topics |
|---|---|---|
| 01 | [SQL & Databases](01-sql-and-databases/README.md) | SQL, Postgres, pgvector, ACID, isolation, B-Tree/EXPLAIN, OLTP vs OLAP, Star/Snowflake |
| 02 | [NoSQL & Caching](02-nosql-and-caching/README.md) | Redis, semantic/exact LLM caching, single-flight, rate limiting |
| 03 | [Data Formats & Storage](03-data-formats-and-storage/README.md) | JSONL vs Parquet/Arrow, DuckDB, partitioned lakes, Lakehouse (Iceberg/Delta) |
| 04 | [Data Pipelines](04-data-pipelines/README.md) | DAGs, retries, caching, idempotent incremental runs, backfills |
| 05 | [Document Processing](05-document-processing/README.md) | PDF/HTML parsing, PII redaction, dedup, chunking, FTS5 (DMP5) |
| 06 | [Datasets & Quality](06-datasets-and-quality/README.md) | Schema validation, near-dup detection, leak-free splits, data contracts |
| 07 | [Distributed Data Processing](07-distributed-data-processing/README.md) | Partitioning, shuffles, data skew & salting, Spark/Ray concepts |
| 08 | [Streaming Systems](08-streaming-systems/README.md) | Kafka logs, consumer groups, offsets, delivery semantics, replay, schema evolution |

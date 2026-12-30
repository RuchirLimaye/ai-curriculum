# 01 - SQL and Postgres: Notes

Goal: model data in tables, query it fluently (joins, aggregates, window functions, CTEs), make it fast (indexes, query plans), keep it correct (constraints, transactions), and use Postgres features that matter for AI systems (JSONB, full-text search, pgvector).

## Contents
1. Relational model and why SQL still wins
2. Schema design: tables, keys, constraints, normalisation
3. Querying: SELECT, filtering, sorting, NULLs
4. Joins
5. Aggregation and GROUP BY
6. Subqueries and CTEs (incl. recursive)
7. Window functions
8. Modifying data: INSERT, UPDATE, DELETE, UPSERT
9. Transactions, isolation, locking
10. Indexes and query plans
11. Postgres specifics: types, JSONB, arrays, full-text search
12. pgvector: vector search in Postgres
13. SQL from Python: drivers, ORMs, migrations, injection safety
14. Operating Postgres: pooling, backups, roles, monitoring
15. SQL for analytics and AI workloads

---

## 1. Relational model and why SQL still wins

- Data lives in **tables** (relations) of **rows** (tuples) with typed **columns**. Relationships are expressed with **keys**, not pointers.
- SQL is **declarative**: you describe the result; the planner chooses how to compute it.
- Strengths: integrity constraints, transactions (ACID), joins, a mature ecosystem, and one language across Postgres, MySQL, SQLite, DuckDB, BigQuery, Snowflake.
- In AI systems SQL stores users, documents, chunk metadata, permissions, jobs, evaluations, feedback, prompts, costs; Postgres + pgvector can even hold the embeddings.

| Engine | Type | Use |
|---|---|---|
| **PostgreSQL** | OLTP server | default application DB; JSONB, FTS, pgvector |
| MySQL/MariaDB | OLTP server | web apps |
| **SQLite** | embedded file DB | local apps, tests, edge, prototypes (used in mini-project) |
| **DuckDB** | embedded OLAP | analytics on files/DataFrames (module 03) |
| BigQuery/Snowflake/Redshift/ClickHouse | warehouses | large-scale analytics |

**OLTP vs OLAP**: OLTP = many small reads/writes (row stores, indexes, transactions). OLAP = scans and aggregates over many rows (column stores).

## 2. Schema design

```sql
CREATE TABLE customers (
  id          INTEGER PRIMARY KEY,                -- Postgres: BIGINT GENERATED ALWAYS AS IDENTITY
  email       TEXT NOT NULL UNIQUE,
  name        TEXT NOT NULL,
  country     TEXT NOT NULL DEFAULT 'IN',
  created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE orders (
  id           INTEGER PRIMARY KEY,
  customer_id  INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
  status       TEXT NOT NULL CHECK (status IN ('pending','paid','shipped','cancelled')),
  total_cents  INTEGER NOT NULL CHECK (total_cents >= 0),
  created_at   TIMESTAMP NOT NULL
);
```
- **Primary key**: unique row identity (surrogate integer/UUID vs natural key). **Foreign key**: references another table's key; enforces referential integrity. `ON DELETE CASCADE | SET NULL | RESTRICT`.
- **Constraints**: `NOT NULL`, `UNIQUE`, `CHECK`, `DEFAULT`, exclusion constraints (Postgres). Push rules into the DB: it is the last line of defence.
- **Relationships**: one-to-many (FK on the "many" side), many-to-many (junction table `order_items(order_id, product_id, qty)`), one-to-one.
- **Normalisation**: 1NF (atomic values), 2NF/3NF (every non-key column depends on the key, the whole key, nothing but the key). Avoids update anomalies. **Denormalise** deliberately for read speed (analytics, caches), knowing the cost.
- **Data types**: integers, `NUMERIC` for money (or integer cents; never float), `TEXT`, `BOOLEAN`, `TIMESTAMPTZ` (store UTC), `DATE`, `UUID`, `JSONB`, arrays, `vector(n)`.
- **Naming**: snake_case, plural table names (or consistent singular), `id`, `<table>_id` foreign keys, `created_at/updated_at`.
- **Soft delete** (`deleted_at`) vs hard delete; **audit tables**; **multi-tenancy** (`tenant_id` on every row + row-level security).

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
    CUSTOMERS {
        int id PK
        text email UK
        text name
        text country
    }
    ORDERS {
        int id PK
        int customer_id FK
        text status
        int total_cents
        timestamp created_at
    }
    ORDER_ITEMS {
        int order_id FK
        int product_id FK
        int qty
        int unit_price_cents
    }
    PRODUCTS {
        int id PK
        text name
        text category
        int price_cents
    }
```

## 3. Querying basics

```sql
SELECT name, country FROM customers WHERE country IN ('IN','US') AND created_at >= '2025-01-01'
ORDER BY created_at DESC, id LIMIT 20 OFFSET 40;
SELECT DISTINCT category FROM products;
SELECT * FROM products WHERE name LIKE 'Lap%';          -- ILIKE in Postgres for case-insensitive
SELECT * FROM orders WHERE total_cents BETWEEN 1000 AND 5000;
SELECT id, CASE WHEN total_cents > 10000 THEN 'large' ELSE 'small' END AS size FROM orders;
SELECT COALESCE(phone, 'n/a') FROM customers;
```
**Logical order of evaluation** (why aliases from SELECT cannot be used in WHERE):
```mermaid
flowchart LR
    F[FROM / JOIN] --> W[WHERE] --> G[GROUP BY] --> H[HAVING] --> S[SELECT] --> D[DISTINCT] --> O[ORDER BY] --> L[LIMIT]
```
**NULL** means unknown: `NULL = NULL` is unknown (not true). Use `IS NULL`, `IS DISTINCT FROM`, `COALESCE`. `COUNT(col)` skips NULLs; `COUNT(*)` does not. `NOT IN (subquery containing NULL)` returns nothing: prefer `NOT EXISTS`.

**Pagination**: `OFFSET` gets slow for deep pages; prefer **keyset pagination**: `WHERE (created_at, id) < (:last_ts, :last_id) ORDER BY created_at DESC, id DESC LIMIT 20`.

## 4. Joins

```sql
SELECT o.id, c.name, o.total_cents
FROM orders o
JOIN customers c ON c.id = o.customer_id;          -- INNER: only matches

SELECT c.name, o.id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id;         -- all customers, NULL if no orders

SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);   -- anti-join: customers without orders
```
| Join | Returns |
|---|---|
| INNER | matching rows only |
| LEFT | all left rows, NULLs where no match |
| RIGHT | all right rows |
| FULL OUTER | all rows from both |
| CROSS | Cartesian product |
| SELF | table joined to itself (hierarchies, pairs) |
| SEMI (`EXISTS`) | left rows having a match (no duplication) |
| ANTI (`NOT EXISTS`) | left rows without a match |

Pitfalls: **row multiplication** when joining one-to-many twice (fan-out: totals double-counted) — aggregate before joining or use subqueries; filters on the right table of a LEFT JOIN placed in `WHERE` silently turn it into an INNER JOIN (put them in `ON`).

## 5. Aggregation

```sql
SELECT c.country, COUNT(*) AS orders, SUM(o.total_cents)/100.0 AS revenue, AVG(o.total_cents) AS avg_cents
FROM orders o JOIN customers c ON c.id = o.customer_id
WHERE o.status = 'paid'
GROUP BY c.country
HAVING COUNT(*) >= 10
ORDER BY revenue DESC;
```
- Every non-aggregated SELECT column must be in `GROUP BY`.
- `WHERE` filters rows before grouping; `HAVING` filters groups.
- Conditional aggregation: `SUM(CASE WHEN status='cancelled' THEN 1 ELSE 0 END)` or Postgres `COUNT(*) FILTER (WHERE status='cancelled')`.
- `COUNT(DISTINCT customer_id)`, `STRING_AGG(name, ', ')` / `GROUP_CONCAT`, `ARRAY_AGG`, `GROUPING SETS`, `ROLLUP`, `CUBE`.
- Percentiles: Postgres `PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latency_ms)`.

## 6. Subqueries and CTEs

```sql
WITH paid AS (
  SELECT customer_id, SUM(total_cents) AS spent FROM orders WHERE status = 'paid' GROUP BY customer_id
),
ranked AS (
  SELECT customer_id, spent, NTILE(10) OVER (ORDER BY spent DESC) AS decile FROM paid
)
SELECT c.name, r.spent FROM ranked r JOIN customers c ON c.id = r.customer_id WHERE r.decile = 1;
```
- CTEs (`WITH`) name intermediate results: readable, testable step by step.
- Scalar subquery (`SELECT (SELECT MAX(...))`), `IN (subquery)`, `EXISTS`, correlated subqueries (reference the outer row; can be slow), `LATERAL` joins (Postgres: per-row subquery, e.g. top-3 per group).
- **Recursive CTE** for trees/graphs (categories, org charts, document sections):
```sql
WITH RECURSIVE tree(id, parent_id, name, depth) AS (
  SELECT id, parent_id, name, 0 FROM categories WHERE parent_id IS NULL
  UNION ALL
  SELECT c.id, c.parent_id, c.name, t.depth + 1 FROM categories c JOIN tree t ON c.parent_id = t.id
)
SELECT * FROM tree ORDER BY depth;
```

## 7. Window functions

Compute across related rows **without collapsing** them.
```sql
SELECT
  customer_id, id, created_at, total_cents,
  ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at)          AS order_seq,
  SUM(total_cents) OVER (PARTITION BY customer_id ORDER BY created_at
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)  AS running_total,
  LAG(created_at) OVER (PARTITION BY customer_id ORDER BY created_at)       AS prev_order_at,
  total_cents * 1.0 / SUM(total_cents) OVER (PARTITION BY customer_id)      AS share_of_customer,
  RANK() OVER (ORDER BY total_cents DESC)                                    AS overall_rank
FROM orders;
```
| Function | Use |
|---|---|
| `ROW_NUMBER` | unique sequence; dedupe ("keep latest per key"), top-N per group |
| `RANK` / `DENSE_RANK` | ranking with ties (gaps / no gaps) |
| `NTILE(n)` | buckets (deciles) |
| `LAG` / `LEAD` | previous/next row (time between events, change detection) |
| `FIRST_VALUE` / `LAST_VALUE` | boundary values (mind the frame) |
| `SUM/AVG/COUNT OVER` | running totals, moving averages, shares |

Frame clauses: `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` (7-row moving average); `RANGE` uses values (time). Top-N per group:
```sql
SELECT * FROM (
  SELECT p.*, ROW_NUMBER() OVER (PARTITION BY category ORDER BY price_cents DESC) AS rn FROM products p
) t WHERE rn <= 3;
```

## 8. Modifying data

```sql
INSERT INTO products (name, category, price_cents) VALUES ('Mouse', 'Electronics', 1999), ('Desk', 'Home', 15999);
INSERT INTO archive SELECT * FROM orders WHERE created_at < '2024-01-01';
UPDATE orders SET status = 'shipped' WHERE id = 42 AND status = 'paid';   -- conditional update = safe state transition
DELETE FROM sessions WHERE expires_at < CURRENT_TIMESTAMP;
-- UPSERT (Postgres and SQLite)
INSERT INTO documents (source_uri, content_hash, updated_at) VALUES ($1, $2, now())
ON CONFLICT (source_uri) DO UPDATE SET content_hash = EXCLUDED.content_hash, updated_at = EXCLUDED.updated_at
WHERE documents.content_hash IS DISTINCT FROM EXCLUDED.content_hash;
-- RETURNING (Postgres, SQLite 3.35+)
INSERT INTO jobs (kind) VALUES ('embed') RETURNING id;
```
Always run `UPDATE/DELETE` with a `WHERE`; test it as a `SELECT` first; do it in a transaction. Bulk loads: `COPY` (Postgres), `executemany`, batches of 1k-10k rows.

## 9. Transactions, isolation, locking

**ACID**: Atomic (all or nothing), Consistent (constraints hold), Isolated (concurrent transactions don't interfere improperly), Durable (committed data survives crashes; WAL).
```sql
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;      -- or ROLLBACK;
```
| Isolation level | Prevents | Notes |
|---|---|---|
| Read committed (Postgres default) | dirty reads | each statement sees committed data at its start |
| Repeatable read | + non-repeatable reads | snapshot for whole transaction |
| Serializable | + phantoms/write skew | may raise serialization failures: retry |

- **MVCC** (Postgres): readers don't block writers; old row versions are cleaned by **VACUUM**.
- Row locks: `SELECT ... FOR UPDATE`; job queues use `FOR UPDATE SKIP LOCKED` so workers grab different rows:
```sql
UPDATE jobs SET status='running', started_at=now()
WHERE id = (SELECT id FROM jobs WHERE status='queued' ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1)
RETURNING id, payload;
```
- **Deadlocks**: two transactions lock rows in opposite order; DB aborts one. Fix: consistent lock order, short transactions, retries.
- Keep transactions short; never hold one open while calling an LLM/HTTP API.

## 10. Indexes and query plans

An index is an auxiliary sorted structure (B-tree by default) that lets the DB find rows without scanning the table.
```sql
CREATE INDEX idx_orders_customer_created ON orders (customer_id, created_at DESC);
CREATE UNIQUE INDEX ux_customers_email ON customers (lower(email));     -- expression index
CREATE INDEX idx_orders_pending ON orders (created_at) WHERE status = 'pending';   -- partial index
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 7 ORDER BY created_at DESC LIMIT 10;
```
| Index type (Postgres) | For |
|---|---|
| B-tree | equality, ranges, sorting (default) |
| Hash | equality only |
| GIN | JSONB containment, arrays, full-text search (`tsvector`), trigram (`pg_trgm`) |
| GiST / SP-GiST | geometric, ranges, nearest neighbour |
| BRIN | huge append-only tables ordered by time |
| HNSW / IVFFlat (pgvector) | approximate vector search |

Rules:
- **Composite index column order** matters: equality columns first, then range/sort column (`(customer_id, created_at)` serves `WHERE customer_id=? ORDER BY created_at`). Leftmost-prefix rule.
- Indexes speed reads but slow writes and use disk; index what your queries filter/join/sort on.
- **Covering index** (`INCLUDE (col)` in Postgres) enables index-only scans.
- Functions on indexed columns (`WHERE lower(email)=...`, `WHERE date(created_at)=...`) bypass a plain index: use expression indexes or range predicates.
- Leading wildcard `LIKE '%term'` cannot use B-tree: use trigram or full-text indexes.
- Read plans: `Seq Scan` (full scan), `Index Scan`, `Index Only Scan`, `Bitmap Heap Scan`, `Nested Loop`/`Hash Join`/`Merge Join`, estimated vs actual rows (bad estimates: run `ANALYZE`). In SQLite: `EXPLAIN QUERY PLAN` shows `SCAN` vs `SEARCH ... USING INDEX`.
- N+1 problem: one query per row from application code; fix with a join or `IN (...)` batch.

## 11. Postgres specifics

- **Types**: `BIGINT IDENTITY`, `UUID` (`gen_random_uuid()`), `TIMESTAMPTZ`, `NUMERIC`, `TEXT[]`, `JSONB`, `INET`, ranges, enums, `vector`.
- **JSONB** (binary JSON) for flexible metadata:
```sql
SELECT id FROM chunks WHERE metadata @> '{"lang": "en", "doc_type": "policy"}';   -- containment (GIN index)
SELECT metadata->>'author' AS author, (metadata->'page')::int AS page FROM chunks;
UPDATE chunks SET metadata = metadata || '{"reviewed": true}';
CREATE INDEX idx_chunks_meta ON chunks USING GIN (metadata jsonb_path_ops);
```
Use JSONB for truly variable attributes; keep frequently-filtered fields as real columns.
- **Full-text search** (keyword/BM25-like retrieval for hybrid RAG):
```sql
ALTER TABLE chunks ADD COLUMN tsv tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED;
CREATE INDEX idx_chunks_tsv ON chunks USING GIN (tsv);
SELECT id, ts_rank_cd(tsv, q) AS score
FROM chunks, websearch_to_tsquery('english', 'refund policy -draft') q
WHERE tsv @@ q ORDER BY score DESC LIMIT 10;
```
SQLite equivalent: **FTS5** virtual tables with `bm25()` ranking (used in the mini-project).
- **Extensions**: `pgvector`, `pg_trgm` (fuzzy match), `pg_stat_statements` (slow queries), `postgis`, `timescaledb`, `pg_cron`.
- **Row-level security** for multi-tenant isolation:
```sql
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON chunks USING (tenant_id = current_setting('app.tenant_id')::uuid);
```
- `LISTEN/NOTIFY` for simple events; materialized views for expensive aggregates (`REFRESH MATERIALIZED VIEW CONCURRENTLY`).

## 12. pgvector: vector search in Postgres

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE chunks (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  doc_id BIGINT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  tenant_id UUID NOT NULL,
  text TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}',
  embedding vector(384) NOT NULL
);
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
SET hnsw.ef_search = 40;
SELECT id, text, 1 - (embedding <=> $1) AS cosine_sim
FROM chunks WHERE tenant_id = $2
ORDER BY embedding <=> $1 LIMIT 5;
```
| Operator | Distance |
|---|---|
| `<->` | L2 |
| `<=>` | cosine distance (1 - cosine similarity) |
| `<#>` | negative inner product |

- **HNSW**: better recall/latency, slower build, more memory; **IVFFlat**: faster build, needs `lists` tuning and data present before building, `probes` at query time.
- Filtering + ANN: very selective filters can return fewer than k results (post-filtering); use iterative scan settings (newer pgvector), partial indexes per tenant, or over-fetch.
- **Hybrid search in one DB**: combine `tsvector` keyword rank and vector distance with Reciprocal Rank Fusion (RRF) in SQL or app code.
- `halfvec` (16-bit) and binary quantisation reduce memory; dimension limits apply to indexes (check your version).
- When to choose pgvector: you already run Postgres, need joins/ACID/RLS with vectors, up to roughly tens of millions of vectors. Dedicated vector DBs (Qdrant, Milvus) scale and filter better at very large sizes (track 04).

```mermaid
flowchart LR
    Q[query text] --> E[embed]
    Q --> T[websearch_to_tsquery]
    E --> V[ORDER BY embedding <=> q LIMIT 50]
    T --> K[tsv @@ q ORDER BY ts_rank LIMIT 50]
    V --> F[RRF fusion]
    K --> F
    F --> R[top 10 chunks + metadata via JOIN documents]
```

## 13. SQL from Python

```python
import sqlite3
con = sqlite3.connect("app.db")
con.row_factory = sqlite3.Row
con.execute("PRAGMA foreign_keys = ON")              # SQLite: FKs are off by default!
with con:                                             # transaction: commit or rollback
    con.execute("INSERT INTO customers (email, name) VALUES (?, ?)", (email, name))
rows = con.execute("SELECT * FROM orders WHERE customer_id = ?", (cid,)).fetchall()
```
```python
import psycopg                                       # psycopg 3 (Postgres)
with psycopg.connect(DATABASE_URL) as conn, conn.cursor() as cur:
    cur.execute("SELECT id, text FROM chunks WHERE tenant_id = %s LIMIT %s", (tenant, 10))
    for row in cur: ...
```
- **Never build SQL with f-strings from user input** (SQL injection). Use parameters (`?`, `%s`, `:name`). Identifiers (table/column names) cannot be parameters: whitelist them.
- Drivers: `sqlite3`, `psycopg` (3), `asyncpg` (fast async), `aiosqlite`. **SQLAlchemy 2.0** (Core + ORM), **SQLModel** (pydantic + SQLAlchemy). ORMs speed CRUD; drop to SQL for analytics.
- **Migrations**: versioned schema changes (Alembic, Flyway, sqitch). Rules: forward-only, small, reviewed, backwards-compatible (expand -> migrate data -> contract), tested on a copy.
- **Connection pooling** in apps (`psycopg_pool`, SQLAlchemy pool) and **PgBouncer** in front of Postgres (Postgres connections are expensive processes).
- Testing: SQLite in-memory for logic tests (dialect differences!), real Postgres in CI via Docker/testcontainers for integration tests.

## 14. Operating Postgres

- Run with Docker locally; managed services in production (RDS/Aurora, Cloud SQL, AlloyDB, Azure, Neon, Supabase).
- **Roles and least privilege**: app role with only needed grants; read-only role for analytics/LLM text-to-SQL tools; no superuser in apps.
- **Backups**: `pg_dump` (logical), base backups + WAL archiving (point-in-time recovery); test restores.
- **Monitoring**: `pg_stat_statements` (top queries), `pg_stat_activity` (running/blocked), slow query log, connections, cache hit ratio, replication lag, table bloat, autovacuum.
- **Scaling**: indexes and query fixes first; read replicas; partitioning (by time/tenant); connection pooling; caching (module 02); vertical scaling; sharding (Citus) last.
- Config basics: `shared_buffers`, `work_mem`, `maintenance_work_mem` (important for HNSW builds), `max_connections`.

## 15. SQL for analytics and AI workloads

- Typical tables in a RAG/LLM app: `tenants, users, documents, document_versions, chunks, embeddings (or vector column), ingestion_jobs, conversations, messages, feedback, eval_runs, eval_results, prompts, llm_calls (tokens, cost, latency)`.
- Useful queries: cost per tenant per day, p95 latency per model, thumbs-down rate per prompt version, documents not re-indexed since last change, top unanswered questions.
- **Text-to-SQL agents**: give a read-only role, a curated schema description, row limits, statement timeouts (`SET statement_timeout = '5s'`), and validate generated SQL (allow-list `SELECT`).
- Dedupe with window functions; sessionisation with `LAG`; funnels with conditional aggregation; cohort retention with date truncation (`date_trunc('month', created_at)`).


---

## Relational Database Internals, OLTP vs OLAP & Lakehouse

- **ACID & Isolation Levels:** Read Uncommitted, Read Committed (no dirty reads), Repeatable Read (snapshot), Serializable (no phantom/write-skew anomalies). Postgres uses MVCC (Multi-Version Concurrency Control) so readers never block writers.
- **Indexing & Query Plans:** B-Tree indexes ($O(\log N)$ range/equality), GIN/GiST for full-text/JSONB, HNSW/IVFFlat for `pgvector`. Always inspect `EXPLAIN (ANALYZE, BUFFERS)` for sequential scans vs index scans.
- **OLTP vs OLAP:** OLTP (row-oriented, high-concurrency point lookups, 3NF normalized) vs OLAP (columnar, vectorized scans, Star/Snowflake schemas with Fact + Dimension tables).
- **Lakehouse:** Open table formats (Apache Iceberg, Delta Lake) add ACID transactions, time travel, and schema evolution on top of Parquet files in object storage.

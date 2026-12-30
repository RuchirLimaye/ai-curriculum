# 01 - SQL and Postgres: Cheatsheet

## Query skeleton (logical order)
```sql
SELECT   col, agg(x) AS a          -- 5
FROM     t JOIN u ON ...           -- 1
WHERE    row_filter                -- 2
GROUP BY col                       -- 3
HAVING   group_filter              -- 4
ORDER BY a DESC                    -- 6
LIMIT 10 OFFSET 0;                 -- 7
```

## DDL
```sql
CREATE TABLE t (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, name TEXT NOT NULL UNIQUE,
  parent_id BIGINT REFERENCES t(id) ON DELETE CASCADE, score NUMERIC(10,2) CHECK (score >= 0),
  meta JSONB NOT NULL DEFAULT '{}', created_at TIMESTAMPTZ NOT NULL DEFAULT now());
ALTER TABLE t ADD COLUMN x TEXT;  ALTER TABLE t DROP COLUMN x;  DROP TABLE IF EXISTS t;
CREATE INDEX ON t (parent_id, created_at DESC);  CREATE INDEX ON t USING GIN (meta);
```

## Joins
| Need | SQL |
|---|---|
| matches only | `JOIN u ON u.t_id = t.id` |
| keep all left | `LEFT JOIN` (right-table filters go in `ON`) |
| has a match | `WHERE EXISTS (SELECT 1 FROM u WHERE u.t_id = t.id)` |
| has no match | `WHERE NOT EXISTS (...)` |
| per-row subquery | `JOIN LATERAL (... LIMIT 3) x ON true` |

## Aggregates
`COUNT(*)` `COUNT(col)` `COUNT(DISTINCT col)` `SUM` `AVG` `MIN` `MAX` `STRING_AGG(x, ',')` `ARRAY_AGG(x)`
`COUNT(*) FILTER (WHERE cond)` / `SUM(CASE WHEN cond THEN 1 ELSE 0 END)`
`PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY x)`

## Window functions
```sql
ROW_NUMBER() OVER (PARTITION BY k ORDER BY ts DESC)        -- latest per key: WHERE rn = 1
RANK() / DENSE_RANK() / NTILE(10) OVER (ORDER BY x DESC)
LAG(x) OVER (PARTITION BY k ORDER BY ts)   LEAD(x) OVER (...)
SUM(x) OVER (PARTITION BY k ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)   -- running total
AVG(x) OVER (ORDER BY d ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)                           -- 7-day moving avg
x * 1.0 / SUM(x) OVER (PARTITION BY k)                                                       -- share
```

## CTEs
```sql
WITH a AS (...), b AS (SELECT ... FROM a) SELECT ... FROM b;
WITH RECURSIVE r AS (base UNION ALL SELECT ... FROM t JOIN r ON t.parent_id = r.id) SELECT * FROM r;
```

## Write
```sql
INSERT INTO t (a, b) VALUES (1, 2) RETURNING id;
INSERT ... ON CONFLICT (key) DO UPDATE SET a = EXCLUDED.a;      -- upsert
INSERT ... ON CONFLICT DO NOTHING;
UPDATE t SET a = 1 WHERE id = 5;        DELETE FROM t WHERE ...;   -- always WHERE
BEGIN; ...; COMMIT;  / ROLLBACK;
SELECT ... FOR UPDATE SKIP LOCKED LIMIT 1;                         -- job queue
```

## NULL rules
`x = NULL` is never true -> `x IS NULL`; `COALESCE(x, default)`; `NULLIF(a, b)`; `a IS DISTINCT FROM b`; avoid `NOT IN` with NULLs (use `NOT EXISTS`).

## Index decision
| Query pattern | Index |
|---|---|
| `WHERE a = ?` | B-tree `(a)` |
| `WHERE a = ? ORDER BY b` | `(a, b)` |
| `WHERE lower(email) = ?` | expression `(lower(email))` |
| `WHERE status = 'pending'` (rare) | partial `WHERE status = 'pending'` |
| JSONB `@>` | GIN |
| full text `@@` | GIN on tsvector |
| `LIKE '%x%'` | GIN trigram (`pg_trgm`) |
| vectors `<=>` | HNSW / IVFFlat |
| huge time-ordered table | BRIN |

`EXPLAIN (ANALYZE, BUFFERS) query;` (Postgres) / `EXPLAIN QUERY PLAN query;` (SQLite) -> look for Seq Scan vs Index Scan, estimated vs actual rows.

## Postgres extras
```sql
meta->>'k'  meta->'k'  meta @> '{"k":"v"}'  meta ? 'k'  meta || '{"x":1}'
to_tsvector('english', text) @@ websearch_to_tsquery('english', 'a -b')  ts_rank_cd(tsv, q)
CREATE EXTENSION vector; embedding vector(384); ORDER BY embedding <=> $1 LIMIT 5;
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
date_trunc('month', ts)  now()  interval '7 days'  generate_series(...)  gen_random_uuid()
```

## SQLite extras
`PRAGMA foreign_keys=ON;` `PRAGMA journal_mode=WAL;` `CREATE VIRTUAL TABLE f USING fts5(text);` `... WHERE f MATCH 'refund AND policy' ORDER BY bm25(f)` `strftime('%Y-%m', ts)` `datetime('now')`

## psql
`\l` dbs `\c db` connect `\dt` tables `\d t` describe `\di` indexes `\x` expanded `\timing` `\q` ; `psql "postgresql://user:pass@host:5432/db"`

## Python
```python
cur.execute("SELECT * FROM t WHERE id = %s", (id_,))     # psycopg: %s placeholders
con.execute("SELECT * FROM t WHERE id = ?", (id_,))       # sqlite3: ? placeholders
# NEVER f"... WHERE name = '{user_input}'"
```

## Safety checklist
Parameterised queries; least-privilege roles; statement timeouts; `WHERE` on every UPDATE/DELETE; migrations reviewed; backups tested; no long transactions around external calls.

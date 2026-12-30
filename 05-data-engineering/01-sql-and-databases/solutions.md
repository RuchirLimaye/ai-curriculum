# 01 - SQL and Postgres: Solutions

All Part B queries are in [solutions_code.py](solutions_code.py) with asserted results (`python solutions_code.py`).

## Part A
1. You state *what* result you want; the query planner/optimiser chooses *how* (join order, indexes, algorithms).
2. Primary key: unique, non-null row identity (one per table). Foreign key: column referencing another table's key, enforcing that the referenced row exists. Unique: no duplicates in the column(s); NULLs usually allowed; many per table.
3. Floats are binary approximations (`0.1 + 0.2 != 0.3`), causing rounding errors in sums; integer cents or `NUMERIC` are exact.
4. FROM/JOIN -> WHERE -> GROUP BY -> HAVING -> SELECT -> DISTINCT -> ORDER BY -> LIMIT. Aliases are created in SELECT, which runs after WHERE (ORDER BY can use them).
5. NULL means unknown; any comparison with NULL is unknown (not true), so the row is filtered. Use `IS NULL`.
6. Rows without a match have NULLs in the right table; `WHERE right.col = ...` removes them, turning it into an inner join. Move the condition into the `ON` clause.
7. WHERE filters individual rows before grouping; HAVING filters groups after aggregation.
8. GROUP BY collapses rows to one per group; window functions keep every input row and add the computed value.
9. Ties for values 100, 100, 90: ROW_NUMBER 1,2,3 (arbitrary order among ties); RANK 1,1,3; DENSE_RANK 1,1,2.
10. Atomicity: a crash mid-transfer won't leave money debited but not credited. Consistency: constraints never violated (no negative stock). Isolation: concurrent transactions don't see half-done work. Durability: committed orders survive a power loss.
11. Many workers claiming jobs from one table: each locks a different queued row without waiting on rows locked by others, avoiding double processing and contention.
12. B-tree on (a, b) is sorted by a first then b; rows for a given b are scattered across all values of a, so the index cannot be searched by b alone (leftmost-prefix rule).
13. Applying a function to the column hides it from a plain index. Use a range: `WHERE created_at >= '2025-01-01' AND created_at < '2025-01-02'` (or an expression index).
14. Untrusted input concatenated into SQL can change the query (`' OR 1=1 --`). Always use parameter placeholders; whitelist identifiers; least-privilege DB roles.
15. When you already run Postgres, need transactions/joins/row-level security together with vectors, and the scale is moderate (up to roughly tens of millions of vectors); it removes a separate system to operate.
16. Multi-Version Concurrency Control keeps old row versions so readers see a consistent snapshot without blocking writers. Dead versions accumulate; VACUUM reclaims space and prevents transaction-ID wraparound.
17. OFFSET scans and discards skipped rows (slow for deep pages, unstable when rows are inserted); keyset pagination seeks from the last seen key using an index (fast, stable).
18. Repeatable, reviewable, versioned changes applied identically in every environment, with rollback/expand-contract strategies; no drift.
19. Fetching a list and then running one query per item (1 + N queries). Fix with a join or a single `WHERE id IN (...)` batch (ORM eager loading).
20. JSONB containment: GIN. Full-text search: GIN on tsvector (or GiST). Vector similarity: HNSW or IVFFlat (pgvector).

## Part B (results on the practice data)
| # | Answer |
|---|---|
| 1 | Asha, Dev |
| 2 | 1850.00 |
| 3 | Electronics 1550, Home 260, Books 40 |
| 4 | Eva |
| 5 | cancelled 1, paid 3, pending 1, shipped 2 (driven from a `VALUES` list so zero-count statuses would appear) |
| 6 | Asha 3 / 1224, Ben 1 / 560, Chen 1 / 45, Dev 1 / 66, Eva 0 / 0 |
| 7 | Books: Textbook, Novel; Electronics: Laptop, Phone; Home: Desk, Lamp |
| 8 | Asha's orders: 1000, 1024, 1224 running total (in currency units) |
| 9 | NULL for the first order, then 36 and 14 days |
| 10 | Asha and Ben (average customer spend is 473.75) |
| 11 | 2025-01 1560, 2025-02 24 (-1536), 2025-03 266 (+242) |
| 12 | Electronics; Electronics > Audio; Electronics > Computers; Electronics > Computers > Laptops; Home |
| 13 | ROW_NUMBER partitioned by `(user_id, event)` ordered by `ts DESC`, keep `rn = 1` |
| 14 | `CREATE UNIQUE INDEX` on name, then `INSERT ... ON CONFLICT(name) DO UPDATE SET price_cents = excluded.price_cents` |
| 15 | plan changes from `SCAN orders` to `SEARCH orders USING INDEX idx_orders_customer (customer_id=?)` |

Note on B6: order counts use `COUNT(DISTINCT o.id)` because joining items repeats each order once per item.

## Part C
- **C1**: Joining `order_items` repeats each order per item, so `COUNT(o.id)` counts items. Use `COUNT(DISTINCT o.id)`, or aggregate items per order in a CTE first, then join. (Revenue is fine here; it would double if you also joined another one-to-many table such as payments.)
- **C2**: `NOT IN` with any NULL in the subquery evaluates to unknown for every row. Use `NOT EXISTS` (or filter `WHERE customer_id IS NOT NULL`).
- **C3**: The WHERE filter on `o.status` discards customers without orders. Put it in `ON`: `LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'`.
- **C4**: `name` is neither grouped nor aggregated (Postgres errors; SQLite silently returns an arbitrary name). Group by both or aggregate (`STRING_AGG(name, ', ')`).
- **C5**: SQL injection. Use `cur.execute("SELECT * FROM users WHERE email = %s", (email,))`.
- **C6**: No WHERE: every order is cancelled. Always add a WHERE, preview with SELECT, wrap in a transaction, and use roles that cannot mass-update in production.

## Part D (outline)
1. `tenants(id PK)`, `users(id PK, tenant_id FK, email, UNIQUE(tenant_id, email))`, `documents(id PK, tenant_id FK, source_uri, title, acl JSONB, UNIQUE(tenant_id, source_uri))`, `document_versions(id PK, document_id FK, content_hash, created_at, UNIQUE(document_id, content_hash))`, `chunks(id PK, tenant_id, version_id FK ON DELETE CASCADE, ordinal, text, metadata JSONB, tsv tsvector GENERATED, embedding vector(n))` with indexes: `(tenant_id, version_id)`, GIN(metadata), GIN(tsv), HNSW(embedding); `conversations(id, tenant_id, user_id)`, `messages(id, conversation_id FK, role, content, created_at, INDEX(conversation_id, created_at))`, `feedback(message_id FK, user_id, rating, comment)`, `llm_calls(id, tenant_id, model, prompt_tokens, completion_tokens, cost_usd, latency_ms, created_at, INDEX(tenant_id, created_at))`. RLS on every tenant-scoped table using `tenant_id`.
2. ```sql
   SELECT d.id FROM documents d
   JOIN source_files s ON s.uri = d.source_uri
   LEFT JOIN index_state i ON i.document_id = d.id
   WHERE i.indexed_hash IS DISTINCT FROM s.content_hash;
   ```
3. `jobs(id PK, kind, payload JSONB, status CHECK IN ('queued','running','done','failed'), attempts INT DEFAULT 0, run_after TIMESTAMPTZ, locked_at, last_error, created_at, INDEX(status, run_after))`; claim:
   ```sql
   UPDATE jobs SET status='running', locked_at=now(), attempts=attempts+1
   WHERE id = (SELECT id FROM jobs WHERE status='queued' AND run_after <= now()
               ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1)
   RETURNING id, kind, payload;
   ```
   plus a reaper that requeues `running` jobs whose `locked_at` is too old.
4. Read-only role limited to approved views; statement timeout and row limit; allow only single `SELECT` statements (parse and validate); schema descriptions with column meanings; log every generated query; no access to PII columns (or masked views); human review for high-impact use.

## Part E
1. `COUNT(*)` counts rows; `COUNT(col)` counts non-NULL values.
2. Read committed.
3. `<=>`.
4. `PRAGMA foreign_keys = ON;` (per connection).
5. `RETURNING`.

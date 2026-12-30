# DMP1 - Knowledge-Base Database: Versioned Documents, Chunks, BM25 Search, Analytics

**Module:** 02-data / 01 SQL and Postgres | **Needs:** Python 3.10+ (stdlib `sqlite3` with FTS5), `pytest` for tests; optional Docker for the Postgres + pgvector version

## Goal
Build the storage layer of a RAG system with plain SQL: a schema for multi-tenant documents and chunks, atomic re-ingestion when a document changes, keyword (BM25) search with filters and snippets, search logging, feedback, and analytics queries. Then see the same design in Postgres with `tsvector`, `pgvector` and a hybrid-search SQL function.

## Files
| File | Purpose |
|---|---|
| `schema.sql` | SQLite schema: documents, chunks, FTS5 index + sync triggers, search_log, feedback |
| `kb.py` | library + CLI: `connect`, `chunk_text`, `upsert_document`, `delete_document`, `search`, analytics, `main` |
| `tests/test_kb.py` | 9 tests (chunking, idempotent upsert, ranking, tenant isolation, filters, injection-safe FTS, cascades, constraints, analytics, CLI) |
| `docker-compose.yml`, `postgres/init.sql` | Postgres 16 + pgvector: same schema with JSONB, generated `tsvector`, HNSW index, `hybrid_search()` (RRF), read-only role |

## Run
```bash
cd mini-project
mkdir -p docs && printf '# Refund policy\n\nRefunds within 30 days.\n' > docs/refunds.md
python kb.py --db kb.db add docs/
python kb.py --db kb.db add docs/          # second run: "unchanged" (hash-based)
python kb.py --db kb.db search "refund days"
python kb.py --db kb.db stats
sqlite3 kb.db ".schema"                    # inspect (if sqlite3 CLI is installed)
pip install pytest && pytest               # 9 tests

# optional: Postgres + pgvector
docker compose up -d
docker compose exec postgres psql -U kb -d kb -c '\d chunks'
```

## How it works

```mermaid
erDiagram
    DOCUMENTS ||--o{ CHUNKS : "split into"
    CHUNKS ||--|| CHUNKS_FTS : "indexed by (triggers)"
    SEARCH_LOG ||--o{ FEEDBACK : receives
    CHUNKS ||--o{ FEEDBACK : "rated in"
    DOCUMENTS {
        int id PK
        text tenant
        text source_uri
        text content_hash
        int version
    }
    CHUNKS {
        int id PK
        int doc_id FK
        int ordinal
        text text
    }
```

### Ingestion (`upsert_document`)
```mermaid
flowchart TD
    T[text] --> H[sha256 hash]
    H --> Q{same tenant + uri exists<br/>with same hash?}
    Q -->|yes| U[return 'unchanged': no writes]
    Q -->|no| TX[BEGIN transaction]
    TX --> D{exists?}
    D -->|yes| UP[UPDATE document, version+1<br/>DELETE old chunks]
    D -->|no| INS[INSERT document]
    UP --> C[chunk_text -> INSERT chunks<br/>triggers update FTS index]
    INS --> C
    C --> CM[COMMIT]
```
- **Idempotency by content hash**: re-running ingestion over unchanged files does nothing; this is how real pipelines avoid re-embedding (expensive) content.
- **Atomic replacement**: `with con:` wraps update + delete + inserts in one transaction, so a search never sees a document with half its chunks, and a crash leaves the old version intact.
- **`UNIQUE (tenant, source_uri)`** makes the natural key explicit; `UNIQUE (doc_id, ordinal)` prevents duplicate chunks.
- **`ON DELETE CASCADE`** removes chunks with their document; the `chunks_ad` trigger removes them from the FTS index.
- SQLite needs `PRAGMA foreign_keys = ON` per connection (off by default): without it, cascades and FK checks silently do nothing (`test_constraints_enforced` guards this).

### Search (`search`)
- `chunks_fts` is an **external-content FTS5** table: it stores only the inverted index; text lives in `chunks`. Three triggers keep them in sync on insert/update/delete.
- `porter unicode61` tokenizer: Unicode-aware tokens plus English stemming (`refunds` matches `refund`).
- `bm25(chunks_fts)` scores relevance (lower is better in SQLite, so the code negates it); `snippet()` returns the matching passage with highlighted terms.
- **Injection-safe query building**: free text is reduced to word tokens, each quoted, joined by `OR` (`to_fts_query`). FTS5 query syntax typed by users (quotes, `AND`, `*`, parentheses) cannot break or alter the query; all values are bound parameters (`?`).
- Tenant isolation and `doc_type` filter are part of the SQL `WHERE` (filters applied in the database, not in Python).

### Analytics
- `zero_result_queries`: `GROUP BY lower(query)` on searches with no results = **content gaps** to fill.
- `document_helpfulness`: CTE + `AVG(helpful)` + `RANK() OVER (...)`: which documents produce helpful answers.
- `stats`: scalar subqueries in one statement with named parameters.

### Postgres version (`postgres/init.sql`)
| SQLite | Postgres |
|---|---|
| `INTEGER PRIMARY KEY` | `BIGINT GENERATED ALWAYS AS IDENTITY` |
| FTS5 + triggers | generated `tsvector` column + GIN index (no triggers needed) |
| `bm25()` | `ts_rank_cd()` with `websearch_to_tsquery` |
| (no vectors) | `embedding vector(384)` + HNSW index (`vector_cosine_ops`) |
| | `hybrid_search()` SQL function: top-50 keyword + top-50 vector, fused by **Reciprocal Rank Fusion** $\sum 1/(60+\text{rank})$ |
| | `kb_reader` read-only role (least privilege) |

## Tasks
Core:
1. Ingest a folder of your own notes; run 10 searches; inspect `search_log` with SQL.
2. Write SQL for: searches per day, p50 latency (use a window function to rank latencies), and the five most-retrieved documents (you will need to log retrieved chunk ids: add a `search_results(search_id, chunk_id, rank)` table).
3. Add a `created_by` column with a migration file `migrations/002_add_created_by.sql` and apply it to an existing DB (`ALTER TABLE`).
4. Use `EXPLAIN QUERY PLAN` on the search query and the analytics queries; add an index where a `SCAN` appears on a large table.

Extensions (pick 2):
- **Postgres port**: run the compose file; port `kb.py` to `psycopg` (`%s` placeholders, `websearch_to_tsquery`); compare rankings.
- **Embeddings**: compute vectors with `sentence-transformers` (`all-MiniLM-L6-v2`, 384-d), store them in Postgres, and call `hybrid_search()`; compare keyword-only vs vector-only vs hybrid on 10 labelled questions.
- **Row-level security**: enable RLS on `documents`/`chunks` with a `tenant` policy and prove a cross-tenant query returns nothing.
- **Soft delete and history**: keep previous versions in a `document_versions` table instead of deleting.
- **Job queue**: add an `ingestion_jobs` table and a worker using `FOR UPDATE SKIP LOCKED` (Postgres).
- **Recall@k evaluation**: create 20 (question, expected document) pairs and measure recall@1/@5 of `search`.

## Acceptance checklist
- [ ] `pytest` passes (9 tests) and you added tests for new features
- [ ] You can explain why ingestion is idempotent and atomic
- [ ] You can explain how the FTS index stays in sync and why user text is quoted before `MATCH`
- [ ] You can read the plan of your queries and justify each index
- [ ] You can explain each part of `hybrid_search()` (two candidate lists, ranks, RRF)

## Troubleshooting
| Problem | Fix |
|---|---|
| `no such module: fts5` | your SQLite build lacks FTS5; use a recent Python (official builds include it) |
| Cascade delete leaves chunks | `PRAGMA foreign_keys = ON` missing on that connection |
| `fts5: syntax error` | a raw user string reached `MATCH`; always go through `to_fts_query` |
| Docker port 5432 busy | a local Postgres is running; change the host port in the compose file |
| `type "vector" does not exist` | use the `pgvector/pgvector` image or `CREATE EXTENSION vector` |

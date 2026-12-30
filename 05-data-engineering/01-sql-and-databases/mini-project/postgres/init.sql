-- Postgres + pgvector version of the knowledge base (runs automatically on first `docker compose up`).
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE documents (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant       TEXT        NOT NULL,
    source_uri   TEXT        NOT NULL,
    title        TEXT        NOT NULL,
    doc_type     TEXT        NOT NULL DEFAULT 'note',
    metadata     JSONB       NOT NULL DEFAULT '{}',
    content_hash TEXT        NOT NULL,
    version      INT         NOT NULL DEFAULT 1,
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant, source_uri)
);

CREATE TABLE chunks (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    doc_id    BIGINT  NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    ordinal   INT     NOT NULL,
    text      TEXT    NOT NULL,
    tsv       tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED,
    embedding vector(384),                 -- e.g. all-MiniLM-L6-v2 / bge-small; NULL until embedded
    UNIQUE (doc_id, ordinal)
);
CREATE INDEX idx_chunks_doc  ON chunks (doc_id);
CREATE INDEX idx_chunks_tsv  ON chunks USING GIN (tsv);
CREATE INDEX idx_chunks_hnsw ON chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX idx_documents_meta ON documents USING GIN (metadata jsonb_path_ops);

CREATE TABLE search_log (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant     TEXT        NOT NULL,
    query      TEXT        NOT NULL,
    n_results  INT         NOT NULL,
    latency_ms REAL        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_search_log_tenant_time ON search_log (tenant, created_at);

-- Hybrid search: keyword (tsvector) + vector (cosine), fused with Reciprocal Rank Fusion.
-- Usage: SELECT * FROM hybrid_search('acme', 'refund policy', '[0.01, ...]'::vector, 5);
CREATE OR REPLACE FUNCTION hybrid_search(p_tenant TEXT, p_query TEXT, p_embedding vector, p_k INT DEFAULT 5)
RETURNS TABLE (chunk_id BIGINT, title TEXT, text TEXT, rrf_score DOUBLE PRECISION)
LANGUAGE sql STABLE AS $$
    WITH kw AS (
        SELECT c.id, ROW_NUMBER() OVER (ORDER BY ts_rank_cd(c.tsv, q) DESC) AS r
        FROM chunks c JOIN documents d ON d.id = c.doc_id, websearch_to_tsquery('english', p_query) q
        WHERE d.tenant = p_tenant AND c.tsv @@ q
        ORDER BY r LIMIT 50
    ),
    vec AS (
        SELECT c.id, ROW_NUMBER() OVER (ORDER BY c.embedding <=> p_embedding) AS r
        FROM chunks c JOIN documents d ON d.id = c.doc_id
        WHERE d.tenant = p_tenant AND c.embedding IS NOT NULL
        ORDER BY c.embedding <=> p_embedding LIMIT 50
    ),
    fused AS (
        SELECT id, SUM(1.0 / (60 + r)) AS score
        FROM (SELECT id, r FROM kw UNION ALL SELECT id, r FROM vec) u
        GROUP BY id
    )
    SELECT c.id, d.title, c.text, f.score
    FROM fused f JOIN chunks c ON c.id = f.id JOIN documents d ON d.id = c.doc_id
    ORDER BY f.score DESC LIMIT p_k;
$$;

-- Least-privilege role for an application or a text-to-SQL tool.
CREATE ROLE kb_reader NOLOGIN;
GRANT SELECT ON documents, chunks, search_log TO kb_reader;

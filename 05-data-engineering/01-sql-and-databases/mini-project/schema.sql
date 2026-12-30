-- Knowledge-base schema (SQLite). Postgres/pgvector equivalent: postgres/init.sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS documents (
    id           INTEGER PRIMARY KEY,
    tenant       TEXT    NOT NULL,
    source_uri   TEXT    NOT NULL,
    title        TEXT    NOT NULL,
    doc_type     TEXT    NOT NULL DEFAULT 'note',
    content_hash TEXT    NOT NULL,
    version      INTEGER NOT NULL DEFAULT 1,
    updated_at   TEXT    NOT NULL DEFAULT (datetime('now')),
    UNIQUE (tenant, source_uri)
);

CREATE TABLE IF NOT EXISTS chunks (
    id       INTEGER PRIMARY KEY,
    doc_id   INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    ordinal  INTEGER NOT NULL,
    text     TEXT    NOT NULL,
    n_chars  INTEGER NOT NULL,
    UNIQUE (doc_id, ordinal)
);
CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(doc_id);

-- External-content FTS5 index kept in sync with chunks by triggers.
CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
    text, content='chunks', content_rowid='id', tokenize='porter unicode61'
);
CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
    INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
END;
CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES ('delete', old.id, old.text);
END;
CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES ('delete', old.id, old.text);
    INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
END;

CREATE TABLE IF NOT EXISTS search_log (
    id         INTEGER PRIMARY KEY,
    tenant     TEXT    NOT NULL,
    query      TEXT    NOT NULL,
    n_results  INTEGER NOT NULL,
    latency_ms REAL    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_search_log_tenant_time ON search_log(tenant, created_at);

CREATE TABLE IF NOT EXISTS feedback (
    id        INTEGER PRIMARY KEY,
    search_id INTEGER NOT NULL REFERENCES search_log(id) ON DELETE CASCADE,
    chunk_id  INTEGER REFERENCES chunks(id) ON DELETE SET NULL,
    helpful   INTEGER NOT NULL CHECK (helpful IN (0, 1))
);

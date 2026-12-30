"""Incremental chunk store with BM25 search (SQLite FTS5): the hand-off point to embedding/vector indexing."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path

from . import PARSER_VERSION
from .chunk import Chunk, chunk_document
from .dedup import text_fingerprint
from .loaders import ParsedDocument, load
from .pii import redact_pii

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS documents (
    doc_id TEXT PRIMARY KEY, source_uri TEXT UNIQUE NOT NULL, title TEXT NOT NULL, doc_type TEXT NOT NULL,
    file_hash TEXT NOT NULL, text_fingerprint TEXT NOT NULL, parser_version TEXT NOT NULL,
    n_chunks INTEGER NOT NULL, pii_counts TEXT NOT NULL, warnings TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS chunks (
    rowid INTEGER PRIMARY KEY,
    chunk_id TEXT UNIQUE NOT NULL,
    doc_id TEXT NOT NULL REFERENCES documents(doc_id) ON DELETE CASCADE,
    ordinal INTEGER NOT NULL, page INTEGER, section_path TEXT NOT NULL,
    text TEXT NOT NULL, embedding_text TEXT NOT NULL, metadata TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(embedding_text, content='chunks', content_rowid='rowid',
                                                         tokenize='porter unicode61');
CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
  INSERT INTO chunks_fts(rowid, embedding_text) VALUES (new.rowid, new.embedding_text); END;
CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
  INSERT INTO chunks_fts(chunks_fts, rowid, embedding_text) VALUES ('delete', old.rowid, old.embedding_text); END;
"""


@dataclass
class IngestReport:
    added: list[str]
    updated: list[str]
    unchanged: list[str]
    deleted: list[str]
    skipped_duplicates: list[tuple[str, str]]
    failed: list[tuple[str, str]]
    chunks_written: int

    def summary(self) -> str:
        return (f"added={len(self.added)} updated={len(self.updated)} unchanged={len(self.unchanged)} "
                f"deleted={len(self.deleted)} duplicates={len(self.skipped_duplicates)} failed={len(self.failed)} "
                f"chunks_written={self.chunks_written}")


class ChunkStore:
    def __init__(self, path: str | Path = ":memory:") -> None:
        self.con = sqlite3.connect(path)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.executescript(SCHEMA)

    # ---- writes ----
    def _replace(self, doc: ParsedDocument, doc_id: str, file_hash: str, fingerprint: str,
                 chunks: list[Chunk], pii: dict[str, int]) -> None:
        with self.con:                                    # atomic: document and its chunks change together
            self.con.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))   # cascades to chunks + FTS
            self.con.execute(
                """INSERT INTO documents (doc_id, source_uri, title, doc_type, file_hash, text_fingerprint,
                   parser_version, n_chunks, pii_counts, warnings) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (doc_id, doc.source_uri, doc.title, doc.doc_type, file_hash, fingerprint, PARSER_VERSION,
                 len(chunks), json.dumps(pii), json.dumps(doc.warnings)))
            self.con.executemany(
                """INSERT INTO chunks (chunk_id, doc_id, ordinal, page, section_path, text, embedding_text, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                [(c.chunk_id, doc_id, c.ordinal, c.page, " > ".join(c.section_path), c.text,
                  c.embedding_text(doc.title), json.dumps(c.metadata)) for c in chunks])

    def ingest_dir(self, root: str | Path, *, max_tokens: int = 400, overlap_tokens: int = 50,
                   patterns: tuple[str, ...] = ("*.pdf", "*.html", "*.htm", "*.md", "*.txt")) -> IngestReport:
        root = Path(root)
        files = sorted({f for p in patterns for f in root.rglob(p) if f.is_file()})
        rep = IngestReport([], [], [], [], [], [], 0)
        seen_uris: set[str] = set()
        fingerprints = {r["text_fingerprint"]: r["source_uri"] for r in self.con.execute(
            "SELECT text_fingerprint, source_uri FROM documents")}

        for f in files:
            uri = str(f)
            seen_uris.add(uri)
            file_hash = hashlib.sha256(f.read_bytes()).hexdigest()
            row = self.con.execute("SELECT doc_id, file_hash, parser_version FROM documents WHERE source_uri = ?",
                                   (uri,)).fetchone()
            if row and row["file_hash"] == file_hash and row["parser_version"] == PARSER_VERSION:
                rep.unchanged.append(uri)
                continue
            try:
                doc = load(f)
            except Exception as e:                        # one bad file must not stop the whole run
                rep.failed.append((uri, f"{type(e).__name__}: {e}"))
                continue
            redacted_pages, pii_total = [], {}
            for page, text in doc.pages:
                red, counts = redact_pii(text)
                redacted_pages.append((page, red))
                for k, v in counts.items():
                    pii_total[k] = pii_total.get(k, 0) + v
            doc.pages = redacted_pages
            fp = text_fingerprint(doc.text)
            if fp in fingerprints and fingerprints[fp] != uri:
                rep.skipped_duplicates.append((uri, fingerprints[fp]))
                continue
            doc_id = row["doc_id"] if row else "d_" + hashlib.sha256(uri.encode()).hexdigest()[:12]
            chunks = chunk_document(doc_id, doc.pages, max_tokens=max_tokens, overlap_tokens=overlap_tokens)
            self._replace(doc, doc_id, file_hash, fp, chunks, pii_total)
            fingerprints[fp] = uri
            rep.chunks_written += len(chunks)
            (rep.updated if row else rep.added).append(uri)

        # Documents that disappeared from the source must disappear from the index.
        root_prefix = str(root)
        for r in self.con.execute("SELECT source_uri FROM documents").fetchall():
            if r["source_uri"].startswith(root_prefix) and r["source_uri"] not in seen_uris:
                with self.con:
                    self.con.execute("DELETE FROM documents WHERE source_uri = ?", (r["source_uri"],))
                rep.deleted.append(r["source_uri"])
        return rep

    # ---- reads ----
    def search(self, query: str, k: int = 5) -> list[dict]:
        tokens = re.findall(r"\w+", query.lower())
        if not tokens:
            return []
        fts = " OR ".join(f'"{t}"' for t in tokens)
        rows = self.con.execute(
            """SELECT c.chunk_id, d.title, d.source_uri, c.page, c.section_path, c.text, bm25(chunks_fts) AS score
               FROM chunks_fts JOIN chunks c ON c.rowid = chunks_fts.rowid JOIN documents d ON d.doc_id = c.doc_id
               WHERE chunks_fts MATCH ? ORDER BY score LIMIT ?""", (fts, k)).fetchall()
        return [{**dict(r), "score": -r["score"]} for r in rows]

    def export_jsonl(self, path: str | Path) -> int:
        """Write chunks + metadata as JSONL: the input for an embedding job (track 04)."""
        n = 0
        with open(path, "w", encoding="utf-8") as f:
            for r in self.con.execute("""SELECT c.chunk_id, c.doc_id, d.title, d.source_uri, c.page, c.section_path,
                                                c.text, c.embedding_text, c.metadata
                                         FROM chunks c JOIN documents d ON d.doc_id = c.doc_id ORDER BY c.doc_id, c.ordinal"""):
                rec = dict(r)
                rec["metadata"] = json.loads(rec["metadata"])
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n += 1
        return n

    def stats(self) -> dict:
        r = self.con.execute("""SELECT (SELECT COUNT(*) FROM documents) AS documents, COUNT(*) AS chunks,
                                       MIN(length(text)) AS min_chars, MAX(length(text)) AS max_chars,
                                       AVG(length(text)) AS avg_chars FROM chunks""").fetchone()
        return dict(r)

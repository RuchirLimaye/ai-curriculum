"""kb: a small knowledge-base store on SQLite with versioned documents, chunks and BM25 search (FTS5).

python kb.py --db kb.db add docs/          # ingest .md/.txt files (tenant 'default')
python kb.py --db kb.db search "refund policy"
python kb.py --db kb.db stats
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sqlite3
import sys
import time
from dataclasses import dataclass
from pathlib import Path

SCHEMA = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
FTS_TOKEN = re.compile(r"\w+", re.UNICODE)


@dataclass(frozen=True)
class Hit:
    chunk_id: int
    doc_title: str
    source_uri: str
    score: float
    snippet: str


def connect(path: str | Path = ":memory:") -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")   # off by default in SQLite, per connection
    con.executescript(SCHEMA)
    return con


def chunk_text(text: str, max_chars: int = 800) -> list[str]:
    """Paragraph-based chunking: pack paragraphs up to max_chars; split oversized paragraphs on sentences."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    pieces: list[str] = []
    for p in paragraphs:
        if len(p) <= max_chars:
            pieces.append(p)
            continue
        buf = ""
        for sentence in re.split(r"(?<=[.!?])\s+", p):
            if buf and len(buf) + len(sentence) + 1 > max_chars:
                pieces.append(buf)
                buf = sentence
            else:
                buf = f"{buf} {sentence}".strip()
        if buf:
            pieces.append(buf)
    chunks: list[str] = []
    for piece in pieces:
        if chunks and len(chunks[-1]) + len(piece) + 2 <= max_chars:
            chunks[-1] = f"{chunks[-1]}\n\n{piece}"
        else:
            chunks.append(piece)
    return chunks


def upsert_document(con: sqlite3.Connection, *, tenant: str, source_uri: str, title: str, text: str,
                    doc_type: str = "note", max_chars: int = 800) -> str:
    """Insert or update a document and its chunks atomically. Returns 'inserted', 'updated' or 'unchanged'."""
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    row = con.execute("SELECT id, content_hash FROM documents WHERE tenant = ? AND source_uri = ?",
                      (tenant, source_uri)).fetchone()
    if row and row["content_hash"] == digest:
        return "unchanged"
    with con:  # one transaction: readers never see a document with half of its chunks
        if row:
            doc_id = row["id"]
            con.execute("""UPDATE documents SET title = ?, doc_type = ?, content_hash = ?, version = version + 1,
                           updated_at = datetime('now') WHERE id = ?""", (title, doc_type, digest, doc_id))
            con.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
            status = "updated"
        else:
            cur = con.execute("""INSERT INTO documents (tenant, source_uri, title, doc_type, content_hash)
                                 VALUES (?, ?, ?, ?, ?)""", (tenant, source_uri, title, doc_type, digest))
            doc_id = cur.lastrowid
            status = "inserted"
        con.executemany("INSERT INTO chunks (doc_id, ordinal, text, n_chars) VALUES (?, ?, ?, ?)",
                        [(doc_id, i, c, len(c)) for i, c in enumerate(chunk_text(text, max_chars))])
    return status


def delete_document(con: sqlite3.Connection, tenant: str, source_uri: str) -> bool:
    with con:
        cur = con.execute("DELETE FROM documents WHERE tenant = ? AND source_uri = ?", (tenant, source_uri))
    return cur.rowcount > 0


def to_fts_query(user_query: str) -> str:
    """Turn free text into a safe FTS5 query: quoted tokens joined by OR (user syntax cannot break the query)."""
    tokens = FTS_TOKEN.findall(user_query.lower())
    return " OR ".join(f'"{t}"' for t in tokens)


def search(con: sqlite3.Connection, query: str, *, tenant: str = "default", k: int = 5,
           doc_type: str | None = None, log: bool = True) -> list[Hit]:
    start = time.perf_counter()
    fts_query = to_fts_query(query)
    hits: list[Hit] = []
    if fts_query:
        sql = """
            SELECT c.id AS chunk_id, d.title, d.source_uri,
                   bm25(chunks_fts) AS score,
                   snippet(chunks_fts, 0, '[', ']', '...', 12) AS snippet
            FROM chunks_fts
            JOIN chunks c    ON c.id = chunks_fts.rowid
            JOIN documents d ON d.id = c.doc_id
            WHERE chunks_fts MATCH ? AND d.tenant = ? AND (? IS NULL OR d.doc_type = ?)
            ORDER BY score            -- bm25() is lower-is-better in SQLite
            LIMIT ?"""
        rows = con.execute(sql, (fts_query, tenant, doc_type, doc_type, k)).fetchall()
        hits = [Hit(r["chunk_id"], r["title"], r["source_uri"], -r["score"], r["snippet"]) for r in rows]
    if log:
        with con:
            con.execute("INSERT INTO search_log (tenant, query, n_results, latency_ms) VALUES (?, ?, ?, ?)",
                        (tenant, query, len(hits), (time.perf_counter() - start) * 1000))
    return hits


def record_feedback(con: sqlite3.Connection, search_id: int, chunk_id: int | None, helpful: bool) -> None:
    with con:
        con.execute("INSERT INTO feedback (search_id, chunk_id, helpful) VALUES (?, ?, ?)",
                    (search_id, chunk_id, int(helpful)))


# ---------- analytics (SQL you would put on a dashboard) ----------
def zero_result_queries(con: sqlite3.Connection, tenant: str, limit: int = 10) -> list[tuple[str, int]]:
    """Content gaps: what users ask that the knowledge base cannot answer."""
    rows = con.execute("""SELECT lower(query) AS q, COUNT(*) AS n FROM search_log
                          WHERE tenant = ? AND n_results = 0
                          GROUP BY q ORDER BY n DESC, q LIMIT ?""", (tenant, limit)).fetchall()
    return [(r["q"], r["n"]) for r in rows]


def document_helpfulness(con: sqlite3.Connection, tenant: str) -> list[dict]:
    """Per document: feedback count, helpful rate, and rank by helpful rate (window function)."""
    rows = con.execute("""
        WITH per_doc AS (
            SELECT d.title, COUNT(*) AS votes, AVG(f.helpful) AS helpful_rate
            FROM feedback f JOIN chunks c ON c.id = f.chunk_id JOIN documents d ON d.id = c.doc_id
            WHERE d.tenant = ? GROUP BY d.id)
        SELECT title, votes, ROUND(helpful_rate, 3) AS helpful_rate,
               RANK() OVER (ORDER BY helpful_rate DESC) AS rank
        FROM per_doc ORDER BY rank, title""", (tenant,)).fetchall()
    return [dict(r) for r in rows]


def stats(con: sqlite3.Connection, tenant: str) -> dict[str, float]:
    r = con.execute("""SELECT
        (SELECT COUNT(*) FROM documents WHERE tenant = :t) AS documents,
        (SELECT COUNT(*) FROM chunks c JOIN documents d ON d.id = c.doc_id WHERE d.tenant = :t) AS chunks,
        (SELECT COUNT(*) FROM search_log WHERE tenant = :t) AS searches,
        (SELECT AVG(latency_ms) FROM search_log WHERE tenant = :t) AS avg_latency_ms""", {"t": tenant}).fetchone()
    return {k: (r[k] or 0) for k in r.keys()}


# ---------- CLI ----------
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="kb")
    p.add_argument("--db", default="kb.db")
    p.add_argument("--tenant", default="default")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("path"); a.add_argument("--doc-type", default="note")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("-k", type=int, default=5)
    s.add_argument("--doc-type")
    sub.add_parser("stats")
    args = p.parse_args(argv)
    con = connect(args.db)

    if args.cmd == "add":
        root = Path(args.path)
        files = [root] if root.is_file() else sorted(f for f in root.rglob("*") if f.suffix in {".md", ".txt"})
        for f in files:
            text = f.read_text(encoding="utf-8", errors="replace")
            title = next((ln.lstrip("# ").strip() for ln in text.splitlines() if ln.strip()), f.stem)
            print(f"{upsert_document(con, tenant=args.tenant, source_uri=str(f), title=title, text=text, doc_type=args.doc_type):9} {f}")
    elif args.cmd == "search":
        for h in search(con, args.query, tenant=args.tenant, k=args.k, doc_type=args.doc_type):
            print(f"{h.score:6.2f}  {h.doc_title}  ({h.source_uri})\n        {h.snippet}")
    elif args.cmd == "stats":
        for k, v in stats(con, args.tenant).items():
            print(f"{k:>15}: {v:.2f}" if isinstance(v, float) else f"{k:>15}: {v}")
        print("zero-result queries:", zero_result_queries(con, args.tenant))
    return 0


if __name__ == "__main__":
    sys.exit(main())

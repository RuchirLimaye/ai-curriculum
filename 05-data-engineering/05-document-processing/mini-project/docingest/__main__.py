"""CLI: python -m docingest ingest sample_docs --db docs.db | search "query" | export chunks.jsonl | stats"""
from __future__ import annotations

import argparse
import sys

from .index import ChunkStore


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="docingest")
    p.add_argument("--db", default="docs.db")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest")
    i.add_argument("path")
    i.add_argument("--max-tokens", type=int, default=400)
    i.add_argument("--overlap-tokens", type=int, default=50)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("-k", type=int, default=5)
    e = sub.add_parser("export")
    e.add_argument("out")
    sub.add_parser("stats")
    a = p.parse_args(argv)
    store = ChunkStore(a.db)

    if a.cmd == "ingest":
        rep = store.ingest_dir(a.path, max_tokens=a.max_tokens, overlap_tokens=a.overlap_tokens)
        print(rep.summary())
        for uri, err in rep.failed:
            print(f"  FAILED {uri}: {err}", file=sys.stderr)
        for dup, orig in rep.skipped_duplicates:
            print(f"  duplicate {dup} == {orig}")
    elif a.cmd == "search":
        for h in store.search(a.query, a.k):
            loc = f"p.{h['page']}" if h["page"] else ""
            print(f"{h['score']:6.2f}  {h['title']} {loc} [{h['section_path']}]\n        {h['text'][:160]}...")
    elif a.cmd == "export":
        print(f"wrote {store.export_jsonl(a.out)} chunks to {a.out}")
    elif a.cmd == "stats":
        print(store.stats())
    return 0


if __name__ == "__main__":
    sys.exit(main())

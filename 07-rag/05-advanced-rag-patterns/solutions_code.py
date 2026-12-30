"""Runnable reference solutions for 04-rag / 04-advanced-rag-patterns worksheet."""
from __future__ import annotations

from typing import Callable


def parent_child_expand(
    child_ids: list[str],
    child_to_parent: dict[str, str],
    parent_texts: dict[str, str],
) -> list[tuple[str, str]]:
    seen: set[str] = set()
    out: list[tuple[str, str]] = []
    for cid in child_ids:
        pid = child_to_parent[cid]
        if pid not in seen:
            seen.add(pid)
            out.append((pid, parent_texts[pid]))
    return out


def route_query(query: str) -> str:
    lowered = query.lower()
    sql_triggers = ("how many", "count", "total", "average", "sum", "top 5")
    return "sql" if any(t in lowered for t in sql_triggers) else "vector"


def corrective_retrieve(
    query: str,
    retrieve_fn: Callable[[str], list[str]],
    rewrite_fn: Callable[[str], str],
    grade_fn: Callable[[str, list[str]], bool],
    *,
    max_rewrites: int = 1,
) -> list[str]:
    q = query
    for attempt in range(max_rewrites + 1):
        docs = retrieve_fn(q)
        if docs and grade_fn(q, docs):
            return docs
        if attempt < max_rewrites:
            q = rewrite_fn(q)
    return []


if __name__ == "__main__":
    expanded = parent_child_expand(
        ["c1", "c2", "c3"],
        {"c1": "p1", "c2": "p1", "c3": "p2"},
        {"p1": "Parent 1", "p2": "Parent 2"},
    )
    assert expanded == [("p1", "Parent 1"), ("p2", "Parent 2")]
    assert route_query("How many orders failed yesterday?") == "sql"
    assert route_query("What is the refund policy?") == "vector"

    docs = corrective_retrieve(
        "vague",
        lambda q: ["good_doc"] if q == "better" else ["noise"],
        lambda _q: "better",
        lambda _q, d: "good_doc" in d,
        max_rewrites=1,
    )
    assert docs == ["good_doc"]
    print("04-advanced-rag-patterns solutions_code.py: all assertions passed.")

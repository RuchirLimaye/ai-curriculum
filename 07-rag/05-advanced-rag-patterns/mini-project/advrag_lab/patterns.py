from __future__ import annotations

from typing import Callable, Sequence


def parent_child_expand(
    child_ids: Sequence[str],
    child_to_parent: dict[str, str],
    parent_texts: dict[str, str],
) -> list[tuple[str, str]]:
    seen: set[str] = set()
    expanded: list[tuple[str, str]] = []
    for cid in child_ids:
        pid = child_to_parent[cid]
        if pid not in seen:
            seen.add(pid)
            expanded.append((pid, parent_texts[pid]))
    return expanded


def multi_query_rrf(
    queries: Sequence[str],
    retrieve_fn: Callable[[str], Sequence[str]],
    *,
    k: int = 60,
    top_k: int = 3,
) -> list[str]:
    scores: dict[str, float] = {}
    for q in queries:
        for rank, doc_id in enumerate(retrieve_fn(q), start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    return [doc_id for doc_id, _ in ranked[:top_k]]


def corrective_retrieve(
    query: str,
    retrieve_fn: Callable[[str], list[str]],
    rewrite_fn: Callable[[str], str],
    grade_fn: Callable[[str, list[str]], bool],
    *,
    max_rewrites: int = 1,
) -> tuple[list[str], int]:
    """Return (relevant_docs, rewrites_used). Returns ([], max_rewrites) on abstain."""
    current_q = query
    for attempt in range(max_rewrites + 1):
        docs = retrieve_fn(current_q)
        if docs and grade_fn(current_q, docs):
            return docs, attempt
        if attempt < max_rewrites:
            current_q = rewrite_fn(current_q)
    return [], max_rewrites


def route_query(query: str) -> str:
    lowered = query.lower()
    if any(t in lowered for t in ("how many", "count", "total", "average", "sum")):
        return "sql"
    if any(t in lowered for t in ("overall themes", "across all", "summarize the corpus")):
        return "graph"
    return "vector"


class TenantSemanticCache:
    """Exact/normalized semantic cache strictly partitioned by tenant_id."""

    def __init__(self) -> None:
        self._store: dict[tuple[str, str], str] = {}

    def put(self, tenant_id: str, normalized_query: str, answer: str) -> None:
        if not tenant_id:
            raise ValueError("tenant_id is required")
        self._store[(tenant_id, normalized_query.strip().lower())] = answer

    def get(self, tenant_id: str, normalized_query: str) -> str | None:
        return self._store.get((tenant_id, normalized_query.strip().lower()))


def run_ablation(
    eval_queries: Sequence[tuple[str, str]],  # (query, expected_doc_id)
    baseline_fn: Callable[[str], list[str]],
    advanced_fn: Callable[[str], list[str]],
) -> dict[str, float]:
    if not eval_queries:
        return {"baseline_recall": 0.0, "advanced_recall": 0.0, "delta": 0.0}
    base_hits = sum(1 for q, gold in eval_queries if gold in baseline_fn(q))
    adv_hits = sum(1 for q, gold in eval_queries if gold in advanced_fn(q))
    base_rec = base_hits / len(eval_queries)
    adv_rec = adv_hits / len(eval_queries)
    return {
        "baseline_recall": round(base_rec, 4),
        "advanced_recall": round(adv_rec, 4),
        "delta": round(adv_rec - base_rec, 4),
    }

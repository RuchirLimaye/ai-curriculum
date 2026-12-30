"""Runnable reference solutions for 04-rag / 01-rag-pipeline worksheet."""
from __future__ import annotations

import math
import re
from typing import Sequence

_CITE_RE = re.compile(r"\[([a-zA-Z0-9_.-]+#\d+)\]")


def cosine_similarity(a: Sequence[float], b: Sequence[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def reciprocal_rank_fusion(
    rankings: Sequence[Sequence[str]],
    *,
    k: int = 60,
) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))


def extract_citations(answer_text: str) -> list[str]:
    return _CITE_RE.findall(answer_text)


def verify_citations(answer_text: str, retrieved_ids: set[str]) -> bool:
    cited = extract_citations(answer_text)
    return len(cited) > 0 and all(cid in retrieved_ids for cid in cited)


def retrieve_for_tenant(
    chunks: Sequence[tuple[str, str, str]],  # (chunk_id, tenant_id, text)
    query_tokens: set[str],
    tenant_id: str,
    top_k: int = 3,
) -> list[str]:
    allowed = [(cid, set(txt.lower().split())) for cid, tid, txt in chunks if tid == tenant_id]
    scored = sorted(
        [(cid, len(query_tokens & toks)) for cid, toks in allowed],
        key=lambda kv: (-kv[1], kv[0]),
    )
    return [cid for cid, score in scored[:top_k] if score > 0]


if __name__ == "__main__":
    assert abs(cosine_similarity([1.0, 0.0], [1.0, 0.0]) - 1.0) < 1e-9
    assert cosine_similarity([0.0, 0.0], [1.0, 0.0]) == 0.0

    fused = reciprocal_rank_fusion([["d1", "d2"], ["d2", "d3"]], k=60)
    assert fused[0][0] == "d2"

    assert verify_citations("See policy [refund#0].", {"refund#0", "sla#0"})
    assert not verify_citations("Hallucinated [fake#9].", {"refund#0"})

    docs = [("a#0", "t1", "refund policy 14 days"), ("b#0", "t2", "refund secret")]
    assert retrieve_for_tenant(docs, {"refund"}, tenant_id="t1") == ["a#0"]
    print("01-rag-pipeline solutions_code.py: all assertions passed.")

"""Runnable reference solutions for 04-rag / 03-rag-evaluation worksheet."""
from __future__ import annotations

import math
from typing import Sequence


def recall_at_k(retrieved_ids: Sequence[str], gold_ids: set[str], k: int) -> float:
    if not gold_ids:
        return 0.0
    top = set(retrieved_ids[:k])
    return 1.0 if (top & gold_ids) else 0.0


def reciprocal_rank(retrieved_ids: Sequence[str], gold_ids: set[str]) -> float:
    for idx, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in gold_ids:
            return 1.0 / idx
    return 0.0


def ndcg_at_k(retrieved_ids: Sequence[str], gold_rel: dict[str, float], k: int) -> float:
    dcg = sum(
        gold_rel.get(doc_id, 0.0) / math.log2(rank + 1)
        for rank, doc_id in enumerate(retrieved_ids[:k], start=1)
    )
    ideal = sorted(gold_rel.values(), reverse=True)[:k]
    idcg = sum(rel / math.log2(rank + 1) for rank, rel in enumerate(ideal, start=1))
    return (dcg / idcg) if idcg > 0.0 else 0.0


def check_ci_gate(
    baseline: dict[str, float],
    candidate: dict[str, float],
    *,
    max_drop: float = 0.02,
) -> bool:
    for key in ("recall_at_k", "mrr", "refusal_accuracy"):
        if candidate[key] < baseline[key] - max_drop:
            return False
    return True


if __name__ == "__main__":
    assert recall_at_k(["a", "b", "c"], {"b"}, k=2) == 1.0
    assert abs(reciprocal_rank(["x", "b", "c"], {"b"}) - 0.5) < 1e-9
    assert abs(ndcg_at_k(["x", "b", "c"], {"b": 1.0}, k=3) - (1.0 / math.log2(3))) < 1e-6
    assert check_ci_gate({"recall_at_k": 0.9, "mrr": 0.7, "refusal_accuracy": 0.95}, {"recall_at_k": 0.91, "mrr": 0.69, "refusal_accuracy": 0.95})
    assert not check_ci_gate({"recall_at_k": 0.9, "mrr": 0.7, "refusal_accuracy": 0.95}, {"recall_at_k": 0.80, "mrr": 0.7, "refusal_accuracy": 0.95})
    print("03-rag-evaluation solutions_code.py: all assertions passed.")

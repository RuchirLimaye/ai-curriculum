from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class EvalRecord:
    query_id: str
    answerable: bool
    gold_ids: frozenset[str]
    retrieved_ids: tuple[str, ...]
    cited_ids: tuple[str, ...]
    abstained: bool


@dataclass(frozen=True)
class SuiteReport:
    recall_at_k: float
    mrr: float
    ndcg_at_k: float
    citation_precision: float
    refusal_accuracy: float


def recall_at_k(retrieved_ids: Sequence[str], gold_ids: frozenset[str], k: int) -> float:
    if not gold_ids:
        return 0.0
    return 1.0 if (set(retrieved_ids[:k]) & gold_ids) else 0.0


def reciprocal_rank(retrieved_ids: Sequence[str], gold_ids: frozenset[str]) -> float:
    for rank, cid in enumerate(retrieved_ids, start=1):
        if cid in gold_ids:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved_ids: Sequence[str], gold_ids: frozenset[str], k: int) -> float:
    if not gold_ids:
        return 0.0
    dcg = sum(
        (1.0 if cid in gold_ids else 0.0) / math.log2(rank + 1)
        for rank, cid in enumerate(retrieved_ids[:k], start=1)
    )
    ideal_hits = min(k, len(gold_ids))
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return (dcg / idcg) if idcg > 0.0 else 0.0


def citation_precision(cited_ids: Sequence[str], retrieved_ids: Sequence[str]) -> float:
    if not cited_ids:
        return 0.0
    ret = set(retrieved_ids)
    valid = sum(1 for c in cited_ids if c in ret)
    return valid / len(cited_ids)


def evaluate_suite(records: Sequence[EvalRecord], *, k: int = 3) -> SuiteReport:
    answerable = [r for r in records if r.answerable]
    unanswerable = [r for r in records if not r.answerable]

    rec = sum(recall_at_k(r.retrieved_ids, r.gold_ids, k) for r in answerable) / len(answerable) if answerable else 0.0
    mrr = sum(reciprocal_rank(r.retrieved_ids, r.gold_ids) for r in answerable) / len(answerable) if answerable else 0.0
    ndcg = sum(ndcg_at_k(r.retrieved_ids, r.gold_ids, k) for r in answerable) / len(answerable) if answerable else 0.0
    cites = (
        sum(citation_precision(r.cited_ids, r.retrieved_ids) for r in answerable) / len(answerable)
        if answerable
        else 0.0
    )
    refusal = (
        sum(1.0 for r in unanswerable if r.abstained) / len(unanswerable)
        if unanswerable
        else 1.0
    )
    return SuiteReport(
        recall_at_k=round(rec, 4),
        mrr=round(mrr, 4),
        ndcg_at_k=round(ndcg, 4),
        citation_precision=round(cites, 4),
        refusal_accuracy=round(refusal, 4),
    )


def ci_regression_gate(
    baseline: SuiteReport,
    candidate: SuiteReport,
    *,
    max_drop: float = 0.02,
) -> tuple[bool, list[str]]:
    failures: list[str] = []
    for metric in ("recall_at_k", "mrr", "citation_precision", "refusal_accuracy"):
        b_val = getattr(baseline, metric)
        c_val = getattr(candidate, metric)
        if c_val < b_val - max_drop:
            failures.append(f"{metric} regressed: {c_val} < {b_val} - {max_drop}")
    return len(failures) == 0, failures

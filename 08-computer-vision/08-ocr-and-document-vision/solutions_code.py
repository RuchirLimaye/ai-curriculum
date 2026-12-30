"""Runnable reference solutions for 05-vision / 02-ocr-vlm-multimodal worksheet."""
from __future__ import annotations

from typing import Sequence


def levenshtein(a: Sequence, b: Sequence) -> int:
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        prev = dp[0]
        dp[0] = i
        for j, cb in enumerate(b, start=1):
            cur = dp[j]
            dp[j] = prev if ca == cb else 1 + min(prev, dp[j], dp[j - 1])
            prev = cur
    return dp[-1]


def character_error_rate(pred: str, ref: str) -> float:
    if not ref:
        return 0.0 if not pred else 1.0
    return levenshtein(pred, ref) / len(ref)


def field_f1(pred: dict[str, str], gold: dict[str, str]) -> float:
    tp = sum(1 for k, v in gold.items() if pred.get(k) == v)
    fp = sum(1 for k in pred if pred.get(k) != gold.get(k))
    fn = sum(1 for k in gold if pred.get(k) != gold[k])
    denom = 2 * tp + fp + fn
    return (2 * tp / denom) if denom > 0 else 1.0


def route_page(*, has_text_layer: bool, has_charts_or_handwriting: bool) -> str:
    if has_charts_or_handwriting:
        return "vlm"
    return "text" if has_text_layer else "ocr_layout"


def maxsim_score(query_vecs: Sequence[Sequence[float]], patch_vecs: Sequence[Sequence[float]]) -> float:
    return sum(
        max(sum(q * p for q, p in zip(qv, pv)) for pv in patch_vecs)
        for qv in query_vecs
    )


if __name__ == "__main__":
    assert abs(character_error_rate("INV-1O42", "INV-1042") - 0.125) < 1e-9
    assert field_f1({"id": "1", "total": "50"}, {"id": "1", "total": "50"}) == 1.0
    assert route_page(has_text_layer=True, has_charts_or_handwriting=False) == "text"
    assert route_page(has_text_layer=False, has_charts_or_handwriting=False) == "ocr_layout"
    assert route_page(has_text_layer=True, has_charts_or_handwriting=True) == "vlm"
    assert abs(maxsim_score([(1.0, 0.0), (0.0, 1.0)], [(1.0, 0.0), (0.2, 0.8)]) - 1.8) < 1e-9
    print("02-ocr-vlm-multimodal solutions_code.py: all assertions passed.")

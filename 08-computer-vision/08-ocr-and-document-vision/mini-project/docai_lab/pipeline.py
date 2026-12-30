from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


def _levenshtein(a: Sequence, b: Sequence) -> int:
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
    return _levenshtein(pred, ref) / len(ref)


def word_error_rate(pred: str, ref: str) -> float:
    ref_words = ref.split()
    pred_words = pred.split()
    if not ref_words:
        return 0.0 if not pred_words else 1.0
    return _levenshtein(pred_words, ref_words) / len(ref_words)


def field_f1(pred: dict[str, str], gold: dict[str, str]) -> float:
    tp = sum(1 for k, v in gold.items() if pred.get(k) == v)
    fp = sum(1 for k in pred if pred.get(k) != gold.get(k))
    fn = sum(1 for k in gold if pred.get(k) != gold[k])
    denom = 2 * tp + fp + fn
    return (2 * tp / denom) if denom > 0 else 1.0


def validate_invoice(extracted: dict[str, float]) -> tuple[bool, str]:
    """Verify subtotal + tax == total; route mismatches to human review."""
    for req in ("subtotal", "tax", "total"):
        if req not in extracted:
            return False, f"human_review: missing '{req}'"
    expected = extracted["subtotal"] + extracted["tax"]
    if abs(expected - extracted["total"]) > 0.01:
        return False, f"human_review: {extracted['subtotal']} + {extracted['tax']} != {extracted['total']}"
    return True, "ok"


def route_page(*, text_sample: str, has_charts_or_handwriting: bool) -> str:
    if has_charts_or_handwriting:
        return "vlm"
    cleaned = text_sample.strip()
    if len(cleaned) < 20:
        return "ocr_layout"
    alpha_ratio = sum(1 for c in cleaned if c.isalpha()) / len(cleaned)
    return "text" if alpha_ratio >= 0.5 else "ocr_layout"


@dataclass(frozen=True)
class PageImage:
    doc_id: str
    page_no: int
    patch_vectors: tuple[tuple[float, ...], ...]


class ColPaliPageIndex:
    """Late-interaction MaxSim index over page-image patch embeddings."""

    def __init__(self) -> None:
        self._pages: list[PageImage] = []

    def add_page(self, page: PageImage) -> None:
        self._pages.append(page)

    @staticmethod
    def maxsim(query_vecs: Sequence[Sequence[float]], patch_vecs: Sequence[Sequence[float]]) -> float:
        if not patch_vecs:
            return 0.0
        return sum(
            max(sum(q * p for q, p in zip(qv, pv)) for pv in patch_vecs)
            for qv in query_vecs
        )

    def search(
        self,
        query_vecs: Sequence[Sequence[float]],
        *,
        top_k: int = 3,
    ) -> list[tuple[str, int, float]]:
        scored = [
            (p.doc_id, p.page_no, self.maxsim(query_vecs, p.patch_vectors))
            for p in self._pages
        ]
        scored.sort(key=lambda item: (-item[2], item[0], item[1]))
        return scored[:top_k]

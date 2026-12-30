"""Runnable reference solutions for 04-rag / 02-vector-databases worksheet."""
from __future__ import annotations

import math
from typing import Sequence


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def binarize(vec: Sequence[float]) -> int:
    bits = 0
    for i, v in enumerate(vec):
        if v > 0.0:
            bits |= 1 << i
    return bits


def hamming_distance(a_bits: int, b_bits: int) -> int:
    return (a_bits ^ b_bits).bit_count()


def binary_search_with_rescore(
    query: Sequence[float],
    docs: dict[str, tuple[float, ...]],
    *,
    top_k: int = 2,
    oversample: int = 5,
) -> list[str]:
    q_bits = binarize(query)
    candidates = sorted(
        docs.keys(),
        key=lambda doc_id: (hamming_distance(q_bits, binarize(docs[doc_id])), doc_id),
    )[:oversample]
    rescored = sorted(candidates, key=lambda doc_id: (-cosine(query, docs[doc_id]), doc_id))
    return rescored[:top_k]


if __name__ == "__main__":
    assert hamming_distance(binarize([1.0, -1.0, 1.0]), binarize([1.0, 1.0, 1.0])) == 1
    corpus = {
        "d1": (0.9, 0.1, 0.0, 0.2),
        "d2": (-0.8, 0.2, 0.5, -0.1),
        "d3": (0.85, 0.15, 0.05, 0.1),
    }
    top = binary_search_with_rescore((0.95, 0.1, 0.0, 0.2), corpus, top_k=2, oversample=3)
    assert top[0] == "d1"
    print("02-vector-databases solutions_code.py: all assertions passed.")

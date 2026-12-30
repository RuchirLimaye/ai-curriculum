"""Exact and near-duplicate detection with word shingles and Jaccard similarity (MinHash LSH for scale)."""
from __future__ import annotations

import hashlib
import re


def text_fingerprint(text: str) -> str:
    norm = re.sub(r"\s+", " ", text.lower()).strip()
    return hashlib.sha256(norm.encode()).hexdigest()


def shingles(text: str, n: int = 5) -> set[tuple[str, ...]]:
    words = re.findall(r"\w+", text.lower())
    if len(words) < n:
        return {tuple(words)} if words else set()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a: str, b: str, n: int = 5) -> float:
    sa, sb = shingles(a, n), shingles(b, n)
    if not sa and not sb:
        return 1.0
    return len(sa & sb) / len(sa | sb)


def near_duplicates(docs: dict[str, str], threshold: float = 0.8, n: int = 5) -> list[tuple[str, str, float]]:
    """All pairs with Jaccard >= threshold. O(n^2): fine for thousands; use MinHash LSH (datasketch) for millions."""
    sh = {k: shingles(v, n) for k, v in docs.items()}
    keys = sorted(docs)
    out = []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            union = sh[a] | sh[b]
            sim = len(sh[a] & sh[b]) / len(union) if union else 1.0
            if sim >= threshold:
                out.append((a, b, round(sim, 3)))
    return out

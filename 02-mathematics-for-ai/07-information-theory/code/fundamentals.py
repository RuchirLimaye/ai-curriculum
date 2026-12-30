"""Entropy, cross-entropy, and KL divergence."""
from __future__ import annotations
import math
from typing import Sequence

def _validate_dist(p: Sequence[float]) -> None:
    if not p or any(x < 0 for x in p) or abs(sum(p) - 1.0) > 1e-6:
        raise ValueError("Invalid probability distribution")

def entropy(p: Sequence[float]) -> float:
    _validate_dist(p)
    return -sum(x * math.log(x) for x in p if x > 0.0)

def cross_entropy(p: Sequence[float], q: Sequence[float]) -> float:
    _validate_dist(p); _validate_dist(q)
    if len(p) != len(q):
        raise ValueError("Length mismatch")
    total = 0.0
    for pi, qi in zip(p, q):
        if pi > 0.0:
            if qi <= 0.0:
                return float("inf")
            total -= pi * math.log(qi)
    return total

def kl_divergence(p: Sequence[float], q: Sequence[float]) -> float:
    return cross_entropy(p, q) - entropy(p)

"""Sample covariance and mean."""
from __future__ import annotations
from typing import Sequence

def mean(xs: Sequence[float]) -> float:
    if not xs:
        raise ValueError("Empty sequence")
    return sum(xs) / len(xs)

def covariance(xs: Sequence[float], ys: Sequence[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("Need equal-length sequences of length >= 2")
    mx, my = mean(xs), mean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (len(xs) - 1)

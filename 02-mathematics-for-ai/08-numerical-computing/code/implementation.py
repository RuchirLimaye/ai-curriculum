"""Welford online variance (avoids catastrophic cancellation in E[X^2]-E[X]^2)."""
from __future__ import annotations
from typing import Iterable

def welford_mean_var(xs: Iterable[float]) -> tuple[float, float]:
    n = 0
    mean = 0.0
    m2 = 0.0
    for x in xs:
        n += 1
        delta = x - mean
        mean += delta / n
        m2 += delta * (x - mean)
    if n < 2:
        raise ValueError("Need at least 2 values")
    return mean, m2 / (n - 1)

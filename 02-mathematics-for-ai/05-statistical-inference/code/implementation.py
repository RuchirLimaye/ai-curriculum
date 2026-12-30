"""Welch two-sample t-statistic and bias-variance estimator."""
from __future__ import annotations
import math
from typing import Sequence

def welch_t_stat(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) < 2 or len(b) < 2:
        raise ValueError("Need >= 2 samples in each group")
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    denom = math.sqrt(va / len(a) + vb / len(b))
    if denom == 0.0:
        return 0.0
    return (ma - mb) / denom

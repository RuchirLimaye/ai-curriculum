"""Numerically stable log-sum-exp and softmax."""
from __future__ import annotations
import math
from typing import Sequence

def _check_finite(xs: Sequence[float]) -> None:
    if not xs:
        raise ValueError("Empty logits")
    if any(not math.isfinite(z) for z in xs):
        raise ValueError("Logits must be finite (no NaN/Inf)")

def log_sum_exp(logits: Sequence[float]) -> float:
    _check_finite(logits)
    m = max(logits)
    return m + math.log(sum(math.exp(z - m) for z in logits))

def stable_softmax(logits: Sequence[float]) -> list[float]:
    _check_finite(logits)
    m = max(logits)
    exps = [math.exp(z - m) for z in logits]
    s = sum(exps)
    return [e / s for e in exps]

"""Selective classification with abstention and split conformal threshold."""
from __future__ import annotations
import math

def selective_predict(probs: list[float], threshold: float = 0.7) -> list[int | None]:
    if not (0.5 <= threshold <= 1.0):
        raise ValueError("threshold must be in [0.5, 1.0]")
    out: list[int | None] = []
    for p in probs:
        if p >= threshold:
            out.append(1)
        elif (1.0 - p) >= threshold:
            out.append(0)
        else:
            out.append(None)  # Abstain
    return out

def conformal_quantile(cal_scores: list[float], alpha: float = 0.1) -> float:
    if not cal_scores or not (0.0 < alpha < 1.0):
        raise ValueError("Invalid calibration scores or alpha")
    n = len(cal_scores)
    q_idx = min(n - 1, math.ceil((n + 1) * (1.0 - alpha)) - 1)
    return sorted(cal_scores)[q_idx]

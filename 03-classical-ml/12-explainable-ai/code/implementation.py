"""Partial Dependence (1D) and counterfactual search for linear binary classifier."""
from __future__ import annotations
from typing import Callable

def partial_dependence_1d(predict_fn: Callable[[list[float]], float], X: list[list[float]], col_idx: int, grid: list[float]) -> list[float]:
    if not X or not grid:
        raise ValueError("Empty X or grid")
    out = []
    for g in grid:
        total = 0.0
        for row in X:
            mod = list(row)
            mod[col_idx] = g
            total += predict_fn(mod)
        out.append(total / len(X))
    return out

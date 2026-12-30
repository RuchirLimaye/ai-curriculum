"""Linear Shapley attribution and permutation importance."""
from __future__ import annotations
from typing import Callable

def linear_shap_values(weights: list[float], x: list[float], expected_x: list[float]) -> list[float]:
    if not (len(weights) == len(x) == len(expected_x)):
        raise ValueError("Dimension mismatch")
    return [w * (xi - exi) for w, xi, exi in zip(weights, x, expected_x)]

def permutation_importance(score_fn: Callable[[list[list[float]], list[int]], float], X: list[list[float]], y: list[int], col_idx: int) -> float:
    if not X or not (0 <= col_idx < len(X[0])):
        raise ValueError("Invalid X or col_idx")
    base = score_fn(X, y)
    # Deterministic cyclic shift permutation
    n = len(X)
    X_perm = [list(row) for row in X]
    for i in range(n):
        X_perm[i][col_idx] = X[(i + 1) % n][col_idx]
    return base - score_fn(X_perm, y)

"""Numerical gradient and Jacobian."""
from __future__ import annotations
from typing import Callable, List

Vector = List[float]
Matrix = List[List[float]]

def numerical_gradient(f: Callable[[Vector], float], x: Vector, h: float = 1e-5) -> Vector:
    if h <= 0:
        raise ValueError("h must be positive")
    grad = []
    for i in range(len(x)):
        xp = list(x); xm = list(x)
        xp[i] += h; xm[i] -= h
        grad.append((f(xp) - f(xm)) / (2.0 * h))
    return grad

def numerical_jacobian(f: Callable[[Vector], Vector], x: Vector, h: float = 1e-5) -> Matrix:
    y0 = f(x)
    m, n = len(y0), len(x)
    J = [[0.0] * n for _ in range(m)]
    for j in range(n):
        xp = list(x); xm = list(x)
        xp[j] += h; xm[j] -= h
        yp, ym = f(xp), f(xm)
        for i in range(m):
            J[i][j] = (yp[i] - ym[i]) / (2.0 * h)
    return J

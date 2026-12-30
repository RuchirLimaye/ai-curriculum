"""Time-series fundamentals: lag autocorrelation, differencing, and error metrics."""
from __future__ import annotations
import math

def difference(xs: list[float], order: int = 1) -> list[float]:
    if order < 1 or len(xs) <= order:
        raise ValueError("Invalid differencing order or series too short")
    cur = list(xs)
    for _ in range(order):
        cur = [cur[i] - cur[i - 1] for i in range(1, len(cur))]
    return cur

def autocorrelation(xs: list[float], lag: int) -> float:
    if lag < 0 or lag >= len(xs) or len(xs) < 2:
        raise ValueError("Invalid lag")
    mu = sum(xs) / len(xs)
    denom = sum((x - mu) ** 2 for x in xs)
    if denom == 0.0:
        return 0.0
    num = sum((xs[t] - mu) * (xs[t - lag] - mu) for t in range(lag, len(xs)))
    return num / denom

def smape(y_true: list[float], y_pred: list[float]) -> float:
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("Length mismatch or empty")
    total = 0.0
    for y, yh in zip(y_true, y_pred):
        denom = (abs(y) + abs(yh)) / 2.0
        total += 0.0 if denom == 0.0 else abs(y - yh) / denom
    return 100.0 * total / len(y_true)

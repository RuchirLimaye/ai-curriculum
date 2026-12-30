"""MLE, MAP, and confidence intervals."""
from __future__ import annotations
import math
from typing import Sequence

def bernoulli_mle(successes: int, trials: int) -> float:
    if trials <= 0 or successes < 0 or successes > trials:
        raise ValueError("Invalid trial counts")
    return successes / trials

def bernoulli_map_beta(successes: int, trials: int, alpha: float = 1.0, beta: float = 1.0) -> float:
    if trials <= 0 or successes < 0 or successes > trials or alpha <= 0 or beta <= 0:
        raise ValueError("Invalid parameters")
    return (successes + alpha - 1.0) / (trials + alpha + beta - 2.0) if (alpha + beta > 2.0) else (successes + alpha) / (trials + alpha + beta)

def mean_ci_95(xs: Sequence[float]) -> tuple[float, float, float]:
    if len(xs) < 2:
        raise ValueError("Need at least 2 samples")
    n = len(xs)
    mu = sum(xs) / n
    var = sum((x - mu) ** 2 for x in xs) / (n - 1)
    se = math.sqrt(var / n)
    margin = 1.96 * se
    return mu, mu - margin, mu + margin

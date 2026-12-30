"""Discrete & continuous probability utilities."""
from __future__ import annotations
import math

def bayes_posterior(prior: float, likelihood_pos: float, false_pos_rate: float) -> float:
    if not (0.0 <= prior <= 1.0 and 0.0 <= likelihood_pos <= 1.0 and 0.0 <= false_pos_rate <= 1.0):
        raise ValueError("Probabilities must be in [0, 1]")
    evidence = likelihood_pos * prior + false_pos_rate * (1.0 - prior)
    if evidence == 0.0:
        raise ValueError("Evidence P(B) cannot be zero")
    return (likelihood_pos * prior) / evidence

def gaussian_pdf(x: float, mu: float = 0.0, sigma: float = 1.0) -> float:
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))

def poisson_pmf(k: int, lam: float) -> float:
    if k < 0 or lam <= 0:
        raise ValueError("Require k >= 0 and lam > 0")
    return math.exp(-lam) * (lam ** k) / math.factorial(k)

"""Runnable reference solutions for 07-devops-mlops / 04-mlops-llmops worksheet."""
from __future__ import annotations

import math


def population_stability_index(expected: list[float], actual: list[float], eps: float = 1e-6) -> float:
    psi = 0.0
    for e, a in zip(expected, actual):
        e_c = max(eps, e)
        a_c = max(eps, a)
        psi += (a_c - e_c) * math.log(a_c / e_c)
    return psi


def canary_should_rollback(
    *,
    baseline_err: float,
    canary_err: float,
    baseline_p95: float,
    canary_p95: float,
    max_p95_ratio: float = 1.25,
) -> bool:
    return canary_err > baseline_err + 0.02 or canary_p95 > baseline_p95 * max_p95_ratio


if __name__ == "__main__":
    assert population_stability_index([0.5, 0.3, 0.2], [0.5, 0.3, 0.2]) < 1e-6
    assert population_stability_index([0.7, 0.2, 0.1], [0.2, 0.3, 0.5]) > 0.25
    assert canary_should_rollback(baseline_err=0.01, canary_err=0.05, baseline_p95=200.0, canary_p95=210.0)
    assert not canary_should_rollback(baseline_err=0.01, canary_err=0.01, baseline_p95=200.0, canary_p95=210.0)
    print("04-mlops-llmops solutions_code.py: all assertions passed.")

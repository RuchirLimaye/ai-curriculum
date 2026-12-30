"""From-scratch observability primitives: PSI, KS statistic, latency percentiles, and LLM cost."""
from __future__ import annotations

from typing import Dict, Mapping, Sequence
import numpy as np


def population_stability_index(
    expected: Sequence[float],
    actual: Sequence[float],
    bins: int = 10,
    eps: float = 1e-6,
) -> float:
    """Compute Population Stability Index (PSI) between expected and actual distributions.

    Uses quantile bin edges derived from `expected` so each baseline bin has
    roughly equal support. Rules of thumb: <0.10 stable, 0.10-0.25 moderate, >=0.25 major.
    """
    exp_arr = np.asarray(expected, dtype=float)
    act_arr = np.asarray(actual, dtype=float)
    if exp_arr.size == 0 or act_arr.size == 0:
        raise ValueError("expected and actual must be non-empty")
    if bins < 1:
        raise ValueError("bins must be >= 1")

    quantiles = np.linspace(0.0, 1.0, bins + 1)
    edges = np.quantile(exp_arr, quantiles)
    edges[0] = -np.inf
    edges[-1] = np.inf
    edges = np.unique(edges)
    if edges.size < 2:
        return 0.0

    exp_counts, _ = np.histogram(exp_arr, bins=edges)
    act_counts, _ = np.histogram(act_arr, bins=edges)

    exp_props = np.clip(exp_counts / exp_arr.size, eps, None)
    act_props = np.clip(act_counts / act_arr.size, eps, None)
    exp_props = exp_props / exp_props.sum()
    act_props = act_props / act_props.sum()

    psi = np.sum((act_props - exp_props) * np.log(act_props / exp_props))
    return float(psi)


def ks_statistic(expected: Sequence[float], actual: Sequence[float]) -> float:
    """Compute the two-sample Kolmogorov-Smirnov statistic D = sup_x |F_1(x) - F_2(x)|."""
    exp_arr = np.sort(np.asarray(expected, dtype=float))
    act_arr = np.sort(np.asarray(actual, dtype=float))
    if exp_arr.size == 0 or act_arr.size == 0:
        raise ValueError("expected and actual must be non-empty")

    all_values = np.concatenate([exp_arr, act_arr])
    cdf_exp = np.searchsorted(exp_arr, all_values, side="right") / exp_arr.size
    cdf_act = np.searchsorted(act_arr, all_values, side="right") / act_arr.size
    return float(np.max(np.abs(cdf_exp - cdf_act)))


def latency_percentiles(latencies_ms: Sequence[float]) -> Dict[str, float]:
    """Return p50, p95, p99, and mean latency in milliseconds."""
    arr = np.asarray(latencies_ms, dtype=float)
    if arr.size == 0:
        raise ValueError("latencies_ms must be non-empty")
    return {
        "p50": float(np.percentile(arr, 50)),
        "p95": float(np.percentile(arr, 95)),
        "p99": float(np.percentile(arr, 99)),
        "mean": float(np.mean(arr)),
    }


def check_latency_budget(
    stage_latencies_ms: Mapping[str, float], total_budget_ms: float
) -> Dict[str, object]:
    """Check whether summed pipeline stage latencies fit inside total_budget_ms."""
    total_ms = float(sum(stage_latencies_ms.values()))
    return {
        "total_ms": total_ms,
        "budget_ms": float(total_budget_ms),
        "within_budget": total_ms <= total_budget_ms,
        "headroom_ms": float(total_budget_ms - total_ms),
    }


def llm_token_cost(
    input_tokens: int,
    output_tokens: int,
    input_price_per_1k: float,
    output_price_per_1k: float,
) -> float:
    """Calculate total USD cost for an LLM call given token counts and 1K-token rates."""
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("token counts must be non-negative")
    return (input_tokens / 1000.0) * input_price_per_1k + (
        output_tokens / 1000.0
    ) * output_price_per_1k

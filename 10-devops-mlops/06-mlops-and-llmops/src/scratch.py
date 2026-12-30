"""From-scratch MLOps primitives: ModelRegistry, shadow eval, canary gate, and PSI drift."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence
import numpy as np


@dataclass
class ModelVersion:
    """Versioned model artifact with full code/data/metric lineage."""

    version: str
    code_sha: str
    data_version: str
    metrics: Dict[str, float] = field(default_factory=dict)
    stage: str = "staging"


class ModelRegistry:
    """In-memory model registry supporting registration, promotion, and rollback."""

    def __init__(self) -> None:
        self._versions: Dict[str, ModelVersion] = {}
        self._prod_history: List[str] = []

    def register(
        self,
        version: str,
        code_sha: str,
        data_version: str,
        metrics: Optional[Mapping[str, float]] = None,
    ) -> ModelVersion:
        if version in self._versions:
            raise ValueError(f"Version {version!r} already registered")
        mv = ModelVersion(
            version=version,
            code_sha=code_sha,
            data_version=data_version,
            metrics=dict(metrics or {}),
            stage="staging",
        )
        self._versions[version] = mv
        return mv

    def promote(self, version: str) -> ModelVersion:
        if version not in self._versions:
            raise KeyError(f"Unknown version {version!r}")
        for mv in self._versions.values():
            if mv.stage == "production":
                mv.stage = "archived"
        target = self._versions[version]
        target.stage = "production"
        self._prod_history.append(version)
        return target

    def rollback(self) -> ModelVersion:
        if len(self._prod_history) < 2:
            raise RuntimeError("No previous production version to roll back to")
        current = self._prod_history.pop()
        self._versions[current].stage = "rolled_back"
        previous = self._prod_history[-1]
        self._versions[previous].stage = "production"
        return self._versions[previous]

    def active_production(self) -> Optional[ModelVersion]:
        if not self._prod_history:
            return None
        return self._versions[self._prod_history[-1]]


def shadow_route_eval(
    prod_fn: Callable[[Any], float],
    shadow_fn: Callable[[Any], float],
    inputs: Sequence[Any],
    tolerance: float = 0.05,
) -> Dict[str, Any]:
    """Run prod_fn and shadow_fn on live inputs; return prod outputs + shadow diagnostics."""
    prod_outputs: List[float] = []
    divergences = 0
    shadow_errors = 0

    for x in inputs:
        p_out = float(prod_fn(x))
        prod_outputs.append(p_out)
        try:
            s_out = float(shadow_fn(x))
            if abs(s_out - p_out) > tolerance:
                divergences += 1
        except Exception:
            shadow_errors += 1

    n = len(inputs)
    return {
        "prod_outputs": prod_outputs,
        "total": n,
        "divergence_rate": divergences / n if n else 0.0,
        "shadow_error_rate": shadow_errors / n if n else 0.0,
    }


def canary_rollout_decision(
    baseline_metrics: Mapping[str, float],
    canary_metrics: Mapping[str, float],
    max_error_rate: float = 0.02,
    max_p99_ms: float = 200.0,
) -> Dict[str, Any]:
    """Decide whether to promote or rollback a canary based on SLOs and baseline quality."""
    reasons: List[str] = []
    if canary_metrics.get("error_rate", 0.0) > max_error_rate:
        reasons.append("error_rate_exceeded")
    if canary_metrics.get("p99_ms", 0.0) > max_p99_ms:
        reasons.append("p99_latency_exceeded")
    if "accuracy" in baseline_metrics and "accuracy" in canary_metrics:
        if canary_metrics["accuracy"] + 1e-9 < baseline_metrics["accuracy"] - 0.02:
            reasons.append("accuracy_regression")

    return {
        "decision": "rollback" if reasons else "promote",
        "reasons": reasons,
    }


def population_stability_index(
    expected: Sequence[float],
    actual: Sequence[float],
    bins: int = 10,
    eps: float = 1e-6,
) -> float:
    """Compute PSI between expected (training) and actual (serving) distributions."""
    exp_arr = np.asarray(expected, dtype=float)
    act_arr = np.asarray(actual, dtype=float)
    if exp_arr.size == 0 or act_arr.size == 0:
        raise ValueError("expected and actual must be non-empty")

    edges = np.quantile(exp_arr, np.linspace(0.0, 1.0, bins + 1))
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
    return float(np.sum((act_props - exp_props) * np.log(act_props / exp_props)))

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Sequence


@dataclass(frozen=True)
class ReleaseBundle:
    version: str
    model_id: str
    prompt_version: str
    embedding_model: str
    index_version: str


@dataclass(frozen=True)
class CanaryStats:
    error_rate: float
    p95_ms: float
    empty_retrieval_rate: float


def population_stability_index(
    expected: Sequence[float],
    actual: Sequence[float],
    *,
    eps: float = 1e-6,
) -> float:
    if len(expected) != len(actual):
        raise ValueError("Distributions must have equal length")
    psi = 0.0
    for e, a in zip(expected, actual):
        ec = max(eps, e)
        ac = max(eps, a)
        psi += (ac - ec) * math.log(ac / ec)
    return round(psi, 6)


def evaluate_canary(baseline: CanaryStats, canary: CanaryStats) -> tuple[bool, str]:
    if canary.error_rate > baseline.error_rate + 0.02:
        return False, "rollback: error_rate regressed"
    if canary.p95_ms > baseline.p95_ms * 1.25:
        return False, "rollback: p95 latency regressed"
    if canary.empty_retrieval_rate > baseline.empty_retrieval_rate + 0.05:
        return False, "rollback: empty_retrieval_rate regressed"
    return True, "promote"


@dataclass
class BundleRegistry:
    bundles: dict[str, ReleaseBundle] = field(default_factory=dict)
    history: list[str] = field(default_factory=list)

    def register(self, bundle: ReleaseBundle) -> None:
        self.bundles[bundle.version] = bundle

    def promote(self, version: str) -> ReleaseBundle:
        if version not in self.bundles:
            raise KeyError(f"Unknown bundle: {version}")
        self.history.append(version)
        return self.bundles[version]

    def rollback(self) -> ReleaseBundle:
        if len(self.history) < 2:
            raise RuntimeError("No previous release to roll back to")
        self.history.pop()
        return self.bundles[self.history[-1]]

    @property
    def active(self) -> ReleaseBundle:
        return self.bundles[self.history[-1]]

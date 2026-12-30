from __future__ import annotations

import math
from dataclasses import dataclass, field


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = math.ceil((p / 100.0) * len(ordered)) - 1
    return ordered[max(0, min(idx, len(ordered) - 1))]


@dataclass(frozen=True)
class RequestSpan:
    trace_id: str
    tenant_id: str
    status_code: int
    latency_ms: float
    cost_usd: float
    empty_retrieval: bool = False


@dataclass
class TenantBudgetGuard:
    daily_limit_usd: float
    spend_by_tenant: dict[str, float] = field(default_factory=dict)

    def allow_and_charge(self, tenant_id: str, cost_usd: float) -> bool:
        current = self.spend_by_tenant.get(tenant_id, 0.0)
        if current + cost_usd > self.daily_limit_usd:
            return False
        self.spend_by_tenant[tenant_id] = current + cost_usd
        return True


@dataclass
class TelemetryCollector:
    spans: list[RequestSpan] = field(default_factory=list)

    def record(self, span: RequestSpan) -> None:
        self.spans.append(span)

    def red_summary(self) -> dict[str, float]:
        if not self.spans:
            return {"count": 0, "error_rate": 0.0, "p50_ms": 0.0, "p95_ms": 0.0, "p99_ms": 0.0, "empty_retrieval_rate": 0.0}
        latencies = [s.latency_ms for s in self.spans]
        errors = sum(1 for s in self.spans if s.status_code >= 500)
        empties = sum(1 for s in self.spans if s.empty_retrieval)
        n = len(self.spans)
        return {
            "count": n,
            "error_rate": round(errors / n, 4),
            "p50_ms": round(percentile(latencies, 50), 2),
            "p95_ms": round(percentile(latencies, 95), 2),
            "p99_ms": round(percentile(latencies, 99), 2),
            "empty_retrieval_rate": round(empties / n, 4),
            "total_cost_usd": round(sum(s.cost_usd for s in self.spans), 6),
        }

    def slo_burn_alert(self, *, slo_availability: float = 0.995, burn_multiplier: float = 5.0) -> bool:
        if not self.spans:
            return False
        error_budget = 1.0 - slo_availability
        err_rate = sum(1 for s in self.spans if s.status_code >= 500) / len(self.spans)
        return err_rate > (error_budget * burn_multiplier)

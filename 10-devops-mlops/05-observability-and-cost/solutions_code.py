"""Runnable reference solutions for 07-devops-mlops / 03-observability-and-cost worksheet."""
from __future__ import annotations

import math


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = math.ceil((p / 100.0) * len(ordered)) - 1
    return ordered[max(0, min(idx, len(ordered) - 1))]


class TenantBudgetGuard:
    def __init__(self, daily_limit_usd: float) -> None:
        self.daily_limit_usd = daily_limit_usd
        self._spend: dict[str, float] = {}

    def record_and_check(self, tenant_id: str, cost_usd: float) -> bool:
        new_total = self._spend.get(tenant_id, 0.0) + cost_usd
        if new_total > self.daily_limit_usd:
            return False
        self._spend[tenant_id] = new_total
        return True


if __name__ == "__main__":
    latencies = [100.0] * 95 + [5000.0] * 5
    assert percentile(latencies, 50) == 100.0
    assert percentile(latencies, 99) == 5000.0

    guard = TenantBudgetGuard(daily_limit_usd=1.0)
    assert guard.record_and_check("t1", 0.6)
    assert not guard.record_and_check("t1", 0.5)
    print("03-observability-and-cost solutions_code.py: all assertions passed.")

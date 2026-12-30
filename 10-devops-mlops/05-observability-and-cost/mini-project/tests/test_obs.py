from __future__ import annotations

import unittest

from obs_lab import RequestSpan, TelemetryCollector, TenantBudgetGuard


class TestObsLab(unittest.TestCase):
    def test_red_percentiles_expose_tail_latency(self) -> None:
        col = TelemetryCollector()
        for i in range(95):
            col.record(RequestSpan(f"ok-{i}", "t1", 200, 100.0, 0.001))
        for i in range(5):
            col.record(RequestSpan(f"slow-{i}", "t1", 200, 3000.0, 0.001))
        summary = col.red_summary()
        self.assertEqual(summary["p50_ms"], 100.0)
        self.assertEqual(summary["p99_ms"], 3000.0)

    def test_slo_burn_alert_triggers_on_high_error_rate(self) -> None:
        col = TelemetryCollector()
        for i in range(9):
            col.record(RequestSpan(f"ok-{i}", "t1", 200, 100.0, 0.001))
        col.record(RequestSpan("err", "t1", 500, 100.0, 0.0))  # 10% error rate >> 5 * 0.5%
        self.assertTrue(col.slo_burn_alert(slo_availability=0.995, burn_multiplier=5.0))

    def test_tenant_budget_guard_enforces_cap(self) -> None:
        guard = TenantBudgetGuard(daily_limit_usd=1.0)
        self.assertTrue(guard.allow_and_charge("acme", 0.7))
        self.assertFalse(guard.allow_and_charge("acme", 0.4))
        self.assertTrue(guard.allow_and_charge("beta", 0.4))

    def test_empty_retrieval_rate_tracked(self) -> None:
        col = TelemetryCollector()
        col.record(RequestSpan("a", "t1", 200, 50.0, 0.0, empty_retrieval=True))
        col.record(RequestSpan("b", "t1", 200, 50.0, 0.001, empty_retrieval=False))
        self.assertEqual(col.red_summary()["empty_retrieval_rate"], 0.5)


if __name__ == "__main__":
    unittest.main()

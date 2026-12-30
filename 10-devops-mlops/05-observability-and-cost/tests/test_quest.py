"""Quest 05 tests: PSI drift, KS statistic, latency percentiles/budget, and LLM token cost."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    check_latency_budget,
    ks_statistic,
    latency_percentiles,
    llm_token_cost,
    population_stability_index,
)


class TestObservabilityQuest(unittest.TestCase):
    def test_psi_stable_vs_shifted(self):
        rng = np.random.default_rng(42)
        baseline = rng.normal(loc=0.0, scale=1.0, size=1000)
        same_dist = rng.normal(loc=0.0, scale=1.0, size=1000)
        shifted_dist = rng.normal(loc=2.0, scale=1.0, size=1000)

        psi_stable = population_stability_index(baseline, same_dist, bins=10)
        psi_shifted = population_stability_index(baseline, shifted_dist, bins=10)

        self.assertLess(psi_stable, 0.10)
        self.assertGreater(psi_shifted, 0.25)

    def test_ks_statistic_bounds_and_shift(self):
        baseline = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertAlmostEqual(ks_statistic(baseline, baseline), 0.0)
        disjoint = [10.0, 11.0, 12.0, 13.0, 14.0]
        self.assertAlmostEqual(ks_statistic(baseline, disjoint), 1.0)

    def test_latency_percentiles_and_tail_spike(self):
        latencies = [20.0] * 98 + [2000.0] * 2
        stats = latency_percentiles(latencies)
        self.assertAlmostEqual(stats["p50"], 20.0)
        self.assertLess(stats["mean"], 65.0)
        self.assertGreater(stats["p99"], 1000.0)

    def test_latency_budget_pass_and_breach(self):
        ok = check_latency_budget(
            {"network": 15.0, "feature_fetch": 25.0, "inference": 35.0, "post": 10.0},
            total_budget_ms=100.0,
        )
        self.assertTrue(ok["within_budget"])
        self.assertAlmostEqual(ok["headroom_ms"], 15.0)

        breach = check_latency_budget(
            {"network": 20.0, "feature_fetch": 45.0, "inference": 50.0, "post": 10.0},
            total_budget_ms=100.0,
        )
        self.assertFalse(breach["within_budget"])
        self.assertAlmostEqual(breach["headroom_ms"], -25.0)

    def test_llm_token_cost(self):
        cost = llm_token_cost(
            input_tokens=2000,
            output_tokens=500,
            input_price_per_1k=0.0015,
            output_price_per_1k=0.0060,
        )
        self.assertAlmostEqual(cost, 0.006)


if __name__ == "__main__":
    unittest.main()

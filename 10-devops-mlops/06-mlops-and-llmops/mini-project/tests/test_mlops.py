from __future__ import annotations

import unittest

from mlops_lab import (
    BundleRegistry,
    CanaryStats,
    ReleaseBundle,
    evaluate_canary,
    population_stability_index,
)


class TestMLOpsLab(unittest.TestCase):
    def test_bundle_promote_and_atomic_rollback(self) -> None:
        reg = BundleRegistry()
        reg.register(ReleaseBundle("v1", "m1", "p1", "e1", "i1"))
        reg.register(ReleaseBundle("v2", "m2", "p2", "e2", "i2"))
        reg.promote("v1")
        reg.promote("v2")
        self.assertEqual(reg.active.version, "v2")
        reg.rollback()
        self.assertEqual(reg.active.version, "v1")

    def test_canary_rolls_back_on_retrieval_or_latency_regression(self) -> None:
        base = CanaryStats(0.01, 200.0, 0.03)
        ok, _ = evaluate_canary(base, CanaryStats(0.01, 220.0, 0.03))
        self.assertTrue(ok)

        bad_ret, msg = evaluate_canary(base, CanaryStats(0.01, 200.0, 0.12))
        self.assertFalse(bad_ret)
        self.assertIn("rollback", msg)

    def test_psi_detects_distribution_shift(self) -> None:
        self.assertLess(population_stability_index([0.5, 0.3, 0.2], [0.5, 0.3, 0.2]), 0.01)
        self.assertGreater(population_stability_index([0.7, 0.2, 0.1], [0.2, 0.3, 0.5]), 0.25)


if __name__ == "__main__":
    unittest.main()

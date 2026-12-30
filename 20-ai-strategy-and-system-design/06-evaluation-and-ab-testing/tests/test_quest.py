"""Unit tests for 20-ai-strategy-and-system-design/06-evaluation-and-ab-testing."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import check_srm, required_sample_size_per_group, two_proportion_z_test


class TestEvaluationAndABTesting(unittest.TestCase):
    def test_sample_size_scales_with_inverse_mde_squared(self):
        n_1pct = required_sample_size_per_group(p0=0.10, mde=0.01, alpha=0.05, power=0.80)
        n_half_pct = required_sample_size_per_group(p0=0.10, mde=0.005, alpha=0.05, power=0.80)
        self.assertGreater(n_1pct, 10000)
        ratio = n_half_pct / n_1pct
        self.assertTrue(3.7 < ratio < 4.3)

    def test_two_proportion_z_test_detects_real_lift(self):
        sig = two_proportion_z_test(conv_a=1000, n_a=10000, conv_b=1150, n_b=10000)
        self.assertTrue(sig["significant_05"])
        self.assertAlmostEqual(sig["lift"], 0.015, places=6)
        self.assertLess(sig["p_value"], 0.01)

        null = two_proportion_z_test(conv_a=1000, n_a=10000, conv_b=1005, n_b=10000)
        self.assertFalse(null["significant_05"])

    def test_srm_detector(self):
        ok = check_srm(5010, 4990, expected_ratio_a=0.5)
        self.assertFalse(ok["srm_detected"])

        broken = check_srm(5500, 4500, expected_ratio_a=0.5)
        self.assertTrue(broken["srm_detected"])
        self.assertLess(broken["p_value"], 1e-6)


if __name__ == "__main__":
    unittest.main()

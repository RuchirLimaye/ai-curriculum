"""Quest 13 tests: Brier score, ECE, and reliability curve vs sklearn."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    brier_score_scratch,
    expected_calibration_error,
    reliability_curve_scratch,
)


class TestCalibrationQuest(unittest.TestCase):
    def test_brier_and_reliability_match_sklearn(self):
        rng = np.random.default_rng(42)
        y_prob = rng.uniform(0.0, 1.0, size=200)
        y_true = (rng.uniform(0.0, 1.0, size=200) < y_prob).astype(int)

        bs_s = brier_score_scratch(y_true, y_prob)
        bs_sk = brier_score_loss(y_true, y_prob)
        self.assertAlmostEqual(bs_s, float(bs_sk), places=6)

        pt_s, pp_s, _ = reliability_curve_scratch(y_true, y_prob, n_bins=8)
        pt_sk, pp_sk = calibration_curve(y_true, y_prob, n_bins=8)
        self.assertTrue(np.allclose(pt_s, pt_sk, atol=1e-6))
        self.assertTrue(np.allclose(pp_s, pp_sk, atol=1e-6))

        ece = expected_calibration_error(y_true, y_prob, n_bins=8)
        self.assertGreaterEqual(ece, 0.0)
        self.assertLess(ece, 0.15)


if __name__ == "__main__":
    unittest.main()

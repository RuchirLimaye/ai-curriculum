"""Quest 08 tests: shift invariance, Kahan precision, and SciPy/NumPy agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import log_sum_exp, stable_softmax, condition_number, kahan_sum
from src.real_tool import scipy_logsumexp_and_softmax


class TestNumericalComputingQuest(unittest.TestCase):
    def test_softmax_shift_invariance_and_overflow_safety(self):
        x = np.array([1.0, 2.0, 3.0])
        shifted = x + 10000.0
        p1 = stable_softmax(x)
        p2 = stable_softmax(shifted)
        self.assertTrue(np.all(np.isfinite(p2)))
        self.assertAlmostEqual(float(np.sum(p2)), 1.0, places=8)
        self.assertTrue(np.allclose(p1, p2, atol=1e-8))

    def test_kahan_sum_beats_naive_sum(self):
        xs = np.array([1e16] + [1.0] * 1000 + [-1e16])
        self.assertEqual(kahan_sum(xs), 1000.0)

    def test_scratch_matches_scipy_and_numpy(self):
        x = np.array([1000.0, 1001.5, 999.0])
        lse_sp, sm_sp = scipy_logsumexp_and_softmax(x)
        self.assertAlmostEqual(log_sum_exp(x), lse_sp, places=8)
        self.assertTrue(np.allclose(stable_softmax(x), sm_sp, atol=1e-8))

        A = np.array([[3.0, 1.0], [1.0, 0.5]])
        self.assertAlmostEqual(condition_number(A), float(np.linalg.cond(A)), places=7)


if __name__ == "__main__":
    unittest.main()

"""Boss Fight verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path
import numpy as np
from scipy.special import log_softmax as scipy_log_softmax

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import stable_log_softmax, solve_regularized


class TestBossFight(unittest.TestCase):
    def test_precision_rescue(self):
        logits = np.array([1e4, 1e4 - 1.0, 1e4 - 50.0])
        A = np.array([[1.0, 1.0], [1.0, 1.0 + 1e-8], [1.0, 1.0 - 1e-8]])
        x_true = np.array([1.0, 1.0])
        b = A @ x_true + np.array([1e-6, -1e-6, 0.0])
        try:
            lsm = stable_log_softmax(logits)
            x_hat = solve_regularized(A, b, reg=1e-3)
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertTrue(np.all(np.isfinite(lsm)))
        self.assertTrue(np.allclose(lsm, scipy_log_softmax(logits), atol=1e-8))
        self.assertLess(np.linalg.norm(x_hat - x_true), 0.1)


if __name__ == "__main__":
    unittest.main()

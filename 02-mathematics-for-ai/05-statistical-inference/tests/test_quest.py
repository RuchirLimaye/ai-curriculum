"""Quest 05 tests: bias-variance/CI properties and scratch == SciPy/sklearn agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import sample_stats, welch_t_stat, bootstrap_ci, ridge_map_fit
from src.real_tool import scipy_welch_t, sklearn_ridge_fit


class TestStatisticalInferenceQuest(unittest.TestCase):
    def test_bootstrap_ci_and_bias_variance_decomposition(self):
        rng = np.random.default_rng(10)
        x = rng.normal(loc=5.0, scale=1.5, size=120)
        low, high = bootstrap_ci(x, n_boot=800, alpha=0.05, seed=10)
        self.assertLess(low, 5.0)
        self.assertGreater(high, 5.0)

        # Empirical Bias^2 + Variance == MSE for sample mean estimator of mu=2.0
        trials = rng.normal(loc=2.0, scale=1.0, size=(500, 20))
        ests = trials.mean(axis=1)
        mse = float(np.mean((ests - 2.0) ** 2))
        bias_sq = float((np.mean(ests) - 2.0) ** 2)
        var = float(np.var(ests, ddof=0))
        self.assertAlmostEqual(mse, bias_sq + var, places=8)

    def test_scratch_matches_scipy_and_sklearn(self):
        rng = np.random.default_rng(3)
        a = rng.normal(loc=1.0, scale=1.2, size=35)
        b = rng.normal(loc=1.8, scale=0.9, size=40)
        t_scratch = welch_t_stat(a, b)
        t_scipy, _ = scipy_welch_t(a, b)
        self.assertAlmostEqual(t_scratch, t_scipy, places=7)

        X = rng.normal(size=(50, 5))
        y = rng.normal(size=50)
        w_scratch = ridge_map_fit(X, y, lam=2.5)
        w_sk = sklearn_ridge_fit(X, y, lam=2.5)
        self.assertTrue(np.allclose(w_scratch, w_sk, atol=1e-6))


if __name__ == "__main__":
    unittest.main()

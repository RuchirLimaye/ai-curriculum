"""Quest 04 tests: probability axioms and scratch == SciPy agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import bayes_update, gaussian_pdf, expectation_and_variance, bayesian_coin_grid
from src.real_tool import scipy_gaussian_pdf, scipy_beta_posterior_grid


class TestProbabilityQuest(unittest.TestCase):
    def test_bayes_and_variance_properties(self):
        prior = np.array([0.01, 0.99])
        lik = np.array([0.99, 0.05])
        post = bayes_update(prior, lik)
        self.assertAlmostEqual(float(np.sum(post)), 1.0, places=8)
        # Base rate fallacy: even with 99% sensitivity, rare 1% disease posterior is < 20%
        self.assertLess(post[0], 0.20)

        ex, var = expectation_and_variance(np.array([0.2, 0.5, 0.3]), np.array([1.0, 2.0, 4.0]))
        self.assertAlmostEqual(ex, 2.4, places=7)
        self.assertGreaterEqual(var, 0.0)
        self.assertAlmostEqual(var, 1.24, places=7)

    def test_scratch_matches_scipy(self):
        xs = np.linspace(-3.0, 3.0, 25)
        self.assertTrue(np.allclose(gaussian_pdf(xs, mu=0.5, sigma=1.7),
                                    scipy_gaussian_pdf(xs, mu=0.5, sigma=1.7), atol=1e-8))
        _, p_scratch = bayesian_coin_grid(heads=14, tails=6, n_grid=101)
        _, p_scipy = scipy_beta_posterior_grid(heads=14, tails=6, n_grid=101)
        self.assertTrue(np.allclose(p_scratch, p_scipy, atol=1e-6))


if __name__ == "__main__":
    unittest.main()

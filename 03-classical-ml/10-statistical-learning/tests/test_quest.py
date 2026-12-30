"""Quest 10 tests: Hoeffding bound and Bias^2 + Variance + Noise identity."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import empirical_bias_variance_decomposition, hoeffding_bound


class TestStatisticalLearningQuest(unittest.TestCase):
    def test_hoeffding_scales_as_inv_sqrt_n(self):
        e1 = hoeffding_bound(n=100, delta=0.05)
        e4 = hoeffding_bound(n=400, delta=0.05)
        self.assertAlmostEqual(e1 / e4, 2.0, places=6)

    def test_bias_variance_identity(self):
        x_eval = np.linspace(-2.0, 2.0, 25)
        def _fp(x_tr, y_tr, x_ev):
            pipe = make_pipeline(PolynomialFeatures(3), StandardScaler(), Ridge(alpha=0.1))
            pipe.fit(x_tr.reshape(-1, 1), y_tr)
            return pipe.predict(x_ev.reshape(-1, 1))

        b2, var, noise_var, tot = empirical_bias_variance_decomposition(
            _fp, x_eval, np.sin, n_trials=200, n_samples=35, noise_std=0.3, seed=7
        )
        self.assertAlmostEqual(tot, b2 + var + noise_var, delta=0.03)


if __name__ == "__main__":
    unittest.main()

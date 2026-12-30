"""Boss Fight 10 verification."""
import sys
import unittest
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.scratch import empirical_bias_variance_decomposition
from starter import best_ridge_alpha


class TestBossFight10(unittest.TestCase):
    def test_total_mse_below_threshold(self):
        try:
            alpha = best_ridge_alpha()
        except NotImplementedError:
            self.skipTest("Boss fight 10 starter not implemented yet")
        x_eval = np.linspace(-2.5, 2.5, 30)
        def _fp(x_tr, y_tr, x_ev):
            pipe = make_pipeline(PolynomialFeatures(7), StandardScaler(), Ridge(alpha=alpha))
            pipe.fit(x_tr.reshape(-1, 1), y_tr)
            return pipe.predict(x_ev.reshape(-1, 1))
        _, _, _, tot = empirical_bias_variance_decomposition(
            _fp, x_eval, np.sin, n_trials=60, n_samples=30, noise_std=0.25, seed=42
        )
        self.assertLess(tot, 0.12)


if __name__ == "__main__":
    unittest.main()

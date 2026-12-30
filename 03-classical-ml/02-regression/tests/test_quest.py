"""Quest 02 tests: finite-difference gradient check and scratch == sklearn agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import ridge_loss_and_grad, fit_ridge_closed_form, fit_ridge_gd
from src.real_tool import load_taxi_features


class TestRegressionQuest(unittest.TestCase):
    def test_gradient_matches_finite_difference(self):
        rng = np.random.default_rng(42)
        X = rng.normal(size=(30, 4))
        y = rng.normal(size=30)
        w = rng.normal(size=4)
        b, lam, eps = 0.3, 0.25, 1e-6

        _, gw, gb = ridge_loss_and_grad(X, y, w, b, lam)
        for j in range(len(w)):
            e = np.zeros_like(w)
            e[j] = eps
            lp, *_ = ridge_loss_and_grad(X, y, w + e, b, lam)
            lm, *_ = ridge_loss_and_grad(X, y, w - e, b, lam)
            self.assertAlmostEqual(gw[j], (lp - lm) / (2 * eps), places=5)

    def test_scratch_closed_form_matches_sklearn_on_taxi(self):
        X_tr, _, y_tr, _ = load_taxi_features()
        X_tr_s = StandardScaler().fit_transform(X_tr)
        lam = 0.01
        w_s, b_s = fit_ridge_closed_form(X_tr_s, y_tr, lam=lam)
        sk = Ridge(alpha=len(X_tr_s) * lam).fit(X_tr_s, y_tr)
        self.assertTrue(np.allclose(w_s, sk.coef_, atol=1e-4))
        self.assertAlmostEqual(b_s, float(sk.intercept_), places=4)

    def test_scratch_gd_matches_closed_form(self):
        rng = np.random.default_rng(7)
        X = StandardScaler().fit_transform(rng.normal(size=(80, 3)))
        y = 2.0 * X[:, 0] - 0.5 * X[:, 1] + 1.0 + rng.normal(0, 0.1, size=80)
        w_cf, b_cf = fit_ridge_closed_form(X, y, lam=0.05)
        w_gd, b_gd, _ = fit_ridge_gd(X, y, lam=0.05, lr=0.1, steps=400)
        self.assertTrue(np.allclose(w_gd, w_cf, atol=1e-4))
        self.assertAlmostEqual(b_gd, b_cf, places=4)


if __name__ == "__main__":
    unittest.main()

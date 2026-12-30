"""Quest 01 tests: scratch split, polynomial OLS, and sklearn agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    fit_poly_ols,
    mse,
    predict_poly_ols,
    train_test_split_scratch,
)


class TestFundamentalsQuest(unittest.TestCase):
    def test_train_test_split_sizes_and_disjoint(self):
        X = np.arange(100).reshape(50, 2)
        y = np.arange(50)
        X_tr, X_te, y_tr, y_te = train_test_split_scratch(X, y, test_size=0.2, seed=7)
        self.assertEqual(len(X_tr), 40)
        self.assertEqual(len(X_te), 10)
        self.assertEqual(set(y_tr).intersection(set(y_te)), set())

    def test_poly_ols_matches_sklearn(self):
        rng = np.random.default_rng(0)
        x = rng.uniform(-3, 3, size=60)
        y = 1.5 - 2.0 * x + 0.8 * (x ** 2) + rng.normal(0, 0.1, size=60)

        w = fit_poly_ols(x, y, degree=2)
        preds_scratch = predict_poly_ols(x, w)

        Phi = PolynomialFeatures(degree=2, include_bias=True).fit_transform(x.reshape(-1, 1))
        sk = LinearRegression(fit_intercept=False).fit(Phi, y)
        preds_sk = sk.predict(Phi)

        self.assertTrue(np.allclose(preds_scratch, preds_sk, atol=1e-6))
        self.assertLess(mse(y, preds_scratch), 0.05)


if __name__ == "__main__":
    unittest.main()

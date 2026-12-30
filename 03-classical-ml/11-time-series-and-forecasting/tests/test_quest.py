"""Quest 11 tests: lag alignment and chronological expanding-window CV."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.linear_model import Ridge

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import create_lag_features, expanding_window_cv_mse


class TestTimeSeriesQuest(unittest.TestCase):
    def test_lag_features_no_future_leakage(self):
        s = np.arange(10, dtype=float)
        X, y = create_lag_features(s, lags=[1, 2])
        self.assertEqual(X.shape, (8, 2))
        self.assertTrue(np.array_equal(y, np.arange(2, 10, dtype=float)))
        self.assertTrue(np.array_equal(X[0], np.array([1.0, 0.0])))

    def test_expanding_window_cv_on_ar1(self):
        rng = np.random.default_rng(7)
        s = np.zeros(120)
        for t in range(1, 120):
            s[t] = 0.8 * s[t - 1] + rng.normal(0, 0.2)
        X, y = create_lag_features(s, lags=[1, 2])
        mses = expanding_window_cv_mse(
            X, y,
            fit_fn=lambda X_tr, y_tr: Ridge(alpha=0.1).fit(X_tr, y_tr),
            pred_fn=lambda m, X_val: m.predict(X_val),
            n_splits=4,
        )
        self.assertEqual(len(mses), 4)
        self.assertLess(float(np.mean(mses)), 0.1)


if __name__ == "__main__":
    unittest.main()

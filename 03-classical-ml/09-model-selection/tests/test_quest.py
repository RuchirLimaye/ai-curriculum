"""Quest 09 tests: K-Fold partitions and agreement with sklearn cross_val_score."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_score

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import cross_val_mse_scratch, kfold_indices


class TestModelSelectionQuest(unittest.TestCase):
    def test_kfold_partition_complete_and_disjoint(self):
        splits = kfold_indices(23, k=5, seed=0)
        val_all = np.concatenate([v for _, v in splits])
        self.assertEqual(len(val_all), 23)
        self.assertEqual(set(val_all), set(range(23)))
        for tr, val in splits:
            self.assertEqual(set(tr).intersection(set(val)), set())

    def test_cv_mse_matches_sklearn(self):
        rng = np.random.default_rng(12)
        X = rng.normal(size=(60, 3))
        y = 1.5 * X[:, 0] - 0.8 * X[:, 1] + rng.normal(0, 0.2, size=60)

        scores_s = cross_val_mse_scratch(
            X,
            y,
            fit_fn=lambda X_tr, y_tr: Ridge(alpha=1.0).fit(X_tr, y_tr),
            pred_fn=lambda m, X_val: m.predict(X_val),
            k=5,
            seed=None,
        )
        scores_sk = -cross_val_score(
            Ridge(alpha=1.0), X, y, cv=KFold(n_splits=5, shuffle=False), scoring="neg_mean_squared_error"
        )
        self.assertTrue(np.allclose(scores_s, scores_sk, atol=1e-6))


if __name__ == "__main__":
    unittest.main()

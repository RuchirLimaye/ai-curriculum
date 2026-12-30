"""Quest 04 tests: impurity, Decision Tree vs sklearn, and Gradient Boosting residual descent."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.datasets import make_classification
from sklearn.tree import DecisionTreeClassifier

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    DecisionTreeClassifierScratch,
    GradientBoostingRegressorScratch,
    entropy_impurity,
    gini_impurity,
)


class TestTreeQuest(unittest.TestCase):
    def test_impurities(self):
        self.assertAlmostEqual(gini_impurity(np.array([1, 1, 1, 1])), 0.0)
        self.assertAlmostEqual(gini_impurity(np.array([0, 0, 1, 1])), 0.5)
        self.assertAlmostEqual(entropy_impurity(np.array([0, 0, 1, 1])), 1.0)

    def test_decision_tree_matches_sklearn_depth2(self):
        X, y = make_classification(
            n_samples=100, n_features=4, n_informative=3, n_redundant=0, random_state=3
        )
        dt_s = DecisionTreeClassifierScratch(max_depth=2).fit(X, y)
        dt_sk = DecisionTreeClassifier(max_depth=2, random_state=3).fit(X, y)
        self.assertTrue(np.array_equal(dt_s.predict(X), dt_sk.predict(X)))

    def test_gradient_boosting_reduces_mse_monotonically(self):
        rng = np.random.default_rng(11)
        X = rng.uniform(-3, 3, size=(80, 2))
        y = 3.0 * (X[:, 0] > 0) - 1.5 * (X[:, 1] < 0) + rng.normal(0, 0.1, size=80)
        gb = GradientBoostingRegressorScratch(n_estimators=25, lr=0.2).fit(X, y)
        hist = gb.train_mse_history_
        self.assertLess(hist[-1], hist[0] * 0.1)
        self.assertTrue(all(hist[i + 1] <= hist[i] + 1e-12 for i in range(len(hist) - 1)))


if __name__ == "__main__":
    unittest.main()

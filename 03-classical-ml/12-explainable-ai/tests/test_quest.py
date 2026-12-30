"""Quest 12 tests: scratch Permutation Importance and PDP vs sklearn.inspection."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import partial_dependence, permutation_importance

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import partial_dependence_1d_scratch, permutation_importance_scratch


class TestXAIQuest(unittest.TestCase):
    def test_permutation_and_pdp_match_sklearn(self):
        rng = np.random.default_rng(42)
        X = rng.normal(size=(120, 3))
        y = 3.0 * X[:, 0] + rng.normal(0, 0.2, size=120)
        rf = RandomForestRegressor(n_estimators=40, max_depth=5, random_state=42).fit(X, y)

        imp_s = permutation_importance_scratch(rf.predict, X, y, n_repeats=8, seed=42)
        imp_sk = permutation_importance(
            rf, X, y, n_repeats=8, random_state=42, scoring="neg_mean_squared_error"
        ).importances_mean
        self.assertEqual(int(np.argmax(imp_s)), 0)
        self.assertEqual(int(np.argmax(imp_sk)), 0)
        self.assertLess(imp_s[2], 0.2)

        grid = np.linspace(-1.5, 1.5, 10)
        pdp_s = partial_dependence_1d_scratch(rf.predict, X, col_idx=0, grid=grid)
        pdp_sk = partial_dependence(
            rf, X, features=[0], custom_values={0: grid}, method="brute"
        )["average"][0]
        self.assertTrue(np.allclose(pdp_s, pdp_sk, atol=1e-6))


if __name__ == "__main__":
    unittest.main()

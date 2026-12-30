"""Quest 08 tests: scratch scalers, imputer, and cyclical encoding."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    MinMaxScalerScratch,
    StandardScalerScratch,
    cyclical_encode,
    mean_imputer_scratch,
)


class TestFeatureEngineeringQuest(unittest.TestCase):
    def test_scalers_match_sklearn(self):
        rng = np.random.default_rng(42)
        X_tr = rng.normal(10, 3, size=(50, 4))
        X_te = rng.normal(10, 3, size=(15, 4))

        s_sc = StandardScalerScratch().fit(X_tr).transform(X_te)
        sk_sc = StandardScaler().fit(X_tr).transform(X_te)
        self.assertTrue(np.allclose(s_sc, sk_sc, atol=1e-6))

        s_mm = MinMaxScalerScratch().fit(X_tr).transform(X_te)
        sk_mm = MinMaxScaler().fit(X_tr).transform(X_te)
        self.assertTrue(np.allclose(s_mm, sk_mm, atol=1e-6))

    def test_cyclical_encode_unit_circle_and_wraparound(self):
        enc = cyclical_encode(np.array([0.0, 6.0, 12.0, 24.0]), period=24.0)
        norms = np.linalg.norm(enc, axis=1)
        self.assertTrue(np.allclose(norms, 1.0, atol=1e-6))
        self.assertTrue(np.allclose(enc[0], enc[3], atol=1e-6))

    def test_mean_imputer_uses_train_only(self):
        X_tr = np.array([[1.0, np.nan], [3.0, 10.0]])
        X_te = np.array([[np.nan, 100.0]])
        tr_imp, te_imp = mean_imputer_scratch(X_tr, X_te)
        self.assertAlmostEqual(tr_imp[0, 1], 10.0)
        self.assertAlmostEqual(te_imp[0, 0], 2.0)


if __name__ == "__main__":
    unittest.main()

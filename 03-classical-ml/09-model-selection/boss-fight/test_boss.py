"""Boss Fight 09 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_taxi_cv_data
from starter import tune_and_evaluate


class TestBossFight09(unittest.TestCase):
    def test_tuned_taxi_rmse(self):
        X_tr, X_te, y_tr, y_te = load_taxi_cv_data()
        try:
            rmse = tune_and_evaluate(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight 09 starter not implemented yet")
        self.assertLess(rmse, 2.50)


if __name__ == "__main__":
    unittest.main()

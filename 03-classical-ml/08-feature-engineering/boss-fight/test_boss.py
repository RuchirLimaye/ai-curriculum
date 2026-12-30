"""Boss Fight 08 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_taxi_engineered_df
from starter import build_and_evaluate


class TestBossFight08(unittest.TestCase):
    def test_engineered_taxi_rmse(self):
        X_tr, X_te, y_tr, y_te = load_taxi_engineered_df()
        try:
            rmse = build_and_evaluate(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight 08 starter not implemented yet")
        self.assertLess(rmse, 2.40)


if __name__ == "__main__":
    unittest.main()

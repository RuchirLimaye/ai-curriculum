"""Boss Fight A2 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_taxi_features
from starter import build_and_evaluate


class TestBossFightA2(unittest.TestCase):
    def test_taxi_tip_rmse(self):
        X_tr, X_te, y_tr, y_te = load_taxi_features()
        try:
            rmse = build_and_evaluate(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight A2 starter not implemented yet")
        self.assertLess(rmse, 2.50)


if __name__ == "__main__":
    unittest.main()

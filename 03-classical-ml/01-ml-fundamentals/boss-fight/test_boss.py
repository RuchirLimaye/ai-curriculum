"""Boss Fight 01 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_taxi_distance_fare
from starter import build_and_evaluate


class TestBossFight01(unittest.TestCase):
    def test_taxi_fare_rmse(self):
        X_tr, X_te, y_tr, y_te = load_taxi_distance_fare()
        try:
            rmse = build_and_evaluate(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight 01 starter not implemented yet")
        self.assertLess(rmse, 4.0)


if __name__ == "__main__":
    unittest.main()

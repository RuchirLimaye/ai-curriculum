"""Boss Fight 12 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_taxi_xai_data
from starter import rank_features


class TestBossFight12(unittest.TestCase):
    def test_unmasks_distractor(self):
        X_tr, X_te, y_tr, y_te, names = load_taxi_xai_data()
        try:
            top, bottom = rank_features(X_tr, X_te, y_tr, y_te, names)
        except NotImplementedError:
            self.skipTest("Boss fight 12 starter not implemented yet")
        self.assertIn(top, ("fare_amount", "trip_distance"))
        self.assertEqual(bottom, "noise_distractor")


if __name__ == "__main__":
    unittest.main()

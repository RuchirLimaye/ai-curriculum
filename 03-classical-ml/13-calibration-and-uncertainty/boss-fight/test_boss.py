"""Boss Fight 13 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_overconfident_dataset
from starter import calibrate_and_evaluate


class TestBossFight13(unittest.TestCase):
    def test_calibrated_ece_below_threshold(self):
        X_tr, X_te, y_tr, y_te = load_overconfident_dataset()
        try:
            brier, ece = calibrate_and_evaluate(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight 13 starter not implemented yet")
        self.assertLess(brier, 0.14)
        self.assertLess(ece, 0.05)


if __name__ == "__main__":
    unittest.main()

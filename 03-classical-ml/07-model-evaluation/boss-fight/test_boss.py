"""Boss Fight 07 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_imbalanced_fraud_data
from starter import train_and_tune_threshold


class TestBossFight07(unittest.TestCase):
    def test_imbalanced_f1(self):
        X_tr, X_te, y_tr, y_te = load_imbalanced_fraud_data()
        try:
            f1 = train_and_tune_threshold(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight 07 starter not implemented yet")
        self.assertGreaterEqual(f1, 0.55)


if __name__ == "__main__":
    unittest.main()

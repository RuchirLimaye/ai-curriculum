"""Boss Fight 04 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_tree_dataset
from starter import build_and_evaluate


class TestBossFight04(unittest.TestCase):
    def test_ensemble_accuracy(self):
        X_tr, X_te, y_tr, y_te = load_tree_dataset()
        try:
            acc = build_and_evaluate(X_tr, X_te, y_tr, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight 04 starter not implemented yet")
        self.assertGreaterEqual(acc, 0.93)


if __name__ == "__main__":
    unittest.main()

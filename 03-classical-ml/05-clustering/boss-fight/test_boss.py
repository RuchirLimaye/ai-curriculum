"""Boss Fight 05 verification."""
import sys
import unittest
from pathlib import Path
from sklearn.metrics import adjusted_rand_score

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_moons_dataset
from starter import cluster_moons


class TestBossFight05(unittest.TestCase):
    def test_moons_ari(self):
        X, y = load_moons_dataset()
        try:
            labels = cluster_moons(X)
        except NotImplementedError:
            self.skipTest("Boss fight 05 starter not implemented yet")
        self.assertGreaterEqual(adjusted_rand_score(y, labels), 0.90)


if __name__ == "__main__":
    unittest.main()

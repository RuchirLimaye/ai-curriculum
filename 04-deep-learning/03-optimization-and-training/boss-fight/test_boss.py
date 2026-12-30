"""Boss Fight verification for 12-layer stabilized network."""
import sys
import unittest
from pathlib import Path
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_deep_stabilized_net


class TestBossFightOptimization(unittest.TestCase):
    def test_deep_net_accuracy(self):
        X, y = make_moons(n_samples=400, noise=0.2, random_state=42)
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
        try:
            acc = train_deep_stabilized_net(X_tr, y_tr, X_te, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight optimization starter not implemented yet")
        self.assertGreaterEqual(acc, 0.90)


if __name__ == "__main__":
    unittest.main()

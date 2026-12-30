"""Boss Fight verification for Long-Range Sequence Echo."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_sequence_echo


def make_echo_dataset(n: int = 400, seq_len: int = 25, seed: int = 42):
    rng = np.random.default_rng(seed)
    X = rng.normal(0.0, 0.2, size=(n, seq_len, 2)).astype(np.float32)
    y = rng.integers(0, 2, size=(n,))
    X[:, 0, 0] = np.where(y == 1, 2.0, -2.0)
    return X, y


class TestBossFightSequence(unittest.TestCase):
    def test_echo_accuracy(self):
        X, y = make_echo_dataset()
        X_tr, X_te = X[:320], X[320:]
        y_tr, y_te = y[:320], y[320:]
        try:
            acc = train_sequence_echo(X_tr, y_tr, X_te, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight sequence starter not implemented yet")
        self.assertGreaterEqual(acc, 0.95)


if __name__ == "__main__":
    unittest.main()

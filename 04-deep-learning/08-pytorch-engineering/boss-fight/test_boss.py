"""Boss Fight verification for Gradient Accumulation Trainer."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_with_accumulation


class TestBossFightEngineering(unittest.TestCase):
    def test_accumulated_trainer_loss(self):
        rng = np.random.default_rng(42)
        X = rng.normal(size=(64, 4)).astype(np.float32)
        y = (2.0 * X[:, :1] - 0.5 * X[:, 1:2]).astype(np.float32)
        try:
            loss = train_with_accumulation(X, y, accum_steps=4, epochs=80)
        except NotImplementedError:
            self.skipTest("Boss fight engineering starter not implemented yet")
        self.assertLess(loss, 0.05)


if __name__ == "__main__":
    unittest.main()

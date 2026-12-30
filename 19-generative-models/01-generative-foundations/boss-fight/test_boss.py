"""Boss Fight verification for Generative Foundations."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import fit_and_sample


class TestBossFightGenFoundations(unittest.TestCase):
    def test_fit_and_sample(self):
        rng = np.random.default_rng(0)
        X = np.vstack([rng.normal([-2, 0], 0.4, (80, 2)), rng.normal([2, 0], 0.4, (80, 2))])
        try:
            ll, samples = fit_and_sample(X, k=2, n_samples=120)
        except NotImplementedError:
            self.skipTest("Boss fight generative foundations starter not implemented yet")
        self.assertTrue(np.isfinite(ll))
        self.assertEqual(samples.shape, (120, 2))
        self.assertLess(float(np.linalg.norm(samples.mean(axis=0) - X.mean(axis=0))), 0.6)


if __name__ == "__main__":
    unittest.main()

"""Boss Fight verification for Multi-Armed Bandits."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import solve_bandit


class TestBossFightBandits(unittest.TestCase):
    def test_adaptive_bandit(self):
        rng = np.random.default_rng(7)
        means = [0.2, 0.5, 1.4, 0.6]
        pull_fn = lambda a: float(rng.normal(means[a], 0.8))
        try:
            avg_r = solve_bandit(pull_fn, n_arms=4, steps=500)
        except NotImplementedError:
            self.skipTest("Boss fight bandits starter not implemented yet")
        self.assertGreaterEqual(avg_r, max(means) - 0.15)


if __name__ == "__main__":
    unittest.main()

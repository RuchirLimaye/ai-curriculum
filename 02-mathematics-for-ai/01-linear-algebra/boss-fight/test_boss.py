"""Boss Fight verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import reconstruct_rank_k, min_rank_for_energy


class TestBossFight(unittest.TestCase):
    def test_svd_compression(self):
        rng = np.random.default_rng(0)
        low_rank = rng.normal(size=(20, 2)) @ rng.normal(size=(2, 15))
        noisy = low_rank + 0.05 * rng.normal(size=(20, 15))
        try:
            k = min_rank_for_energy(noisy, target_energy=0.90)
            approx = reconstruct_rank_k(noisy, k)
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertLessEqual(k, 3)
        energy = np.linalg.norm(approx, "fro") ** 2 / np.linalg.norm(noisy, "fro") ** 2
        self.assertGreaterEqual(energy, 0.90)


if __name__ == "__main__":
    unittest.main()

"""Boss Fight verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import fit_kl_distribution


class TestBossFight(unittest.TestCase):
    def test_forward_and_reverse_kl_fit(self):
        p = np.array([0.45, 0.05, 0.05, 0.45])
        try:
            q_fwd = fit_kl_distribution(p, mode="forward", steps=400, lr=0.25)
            q_rev = fit_kl_distribution(p, mode="reverse", steps=400, lr=0.25)
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertTrue(np.allclose(q_fwd, p, atol=0.02))
        self.assertTrue(np.allclose(q_rev, p, atol=0.02))


if __name__ == "__main__":
    unittest.main()

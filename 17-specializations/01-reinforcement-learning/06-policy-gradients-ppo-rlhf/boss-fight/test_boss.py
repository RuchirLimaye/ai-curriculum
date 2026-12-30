"""Boss Fight verification for PPO & RLHF."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import ppo_objective


class TestBossFightPPO(unittest.TestCase):
    def test_ppo_objective(self):
        ratios = np.array([1.5, 0.5])
        advs = np.array([2.0, -2.0])
        try:
            obj = ppo_objective(ratios, advs, eps_clip=0.2)
        except NotImplementedError:
            self.skipTest("Boss fight PPO starter not implemented yet")
        # For r=1.5, A=2 -> min(3.0, 2.4) = 2.4; for r=0.5, A=-2 -> min(-1.0, -1.6) = -1.6
        self.assertAlmostEqual(obj, 0.4, places=5)


if __name__ == "__main__":
    unittest.main()

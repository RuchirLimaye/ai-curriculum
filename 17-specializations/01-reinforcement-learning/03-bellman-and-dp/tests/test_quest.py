"""Quest 03 tests: Value Iteration == Policy Iteration and Bellman contraction."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import build_gridworld_mdp, value_iteration, policy_iteration


class TestBellmanDPQuest(unittest.TestCase):
    def test_value_and_policy_iteration_agree(self):
        P, R = build_gridworld_mdp(size=4, slip=0.15)
        V_vi, pi_vi, deltas = value_iteration(P, R, gamma=0.9)
        V_pi, pi_pi = policy_iteration(P, R, gamma=0.9)
        self.assertTrue(np.allclose(V_vi, V_pi, atol=1e-4))
        self.assertTrue(np.array_equal(pi_vi, pi_pi))
        self.assertLess(deltas[-1], 1e-5)


if __name__ == "__main__":
    unittest.main()

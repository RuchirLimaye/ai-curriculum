"""Boss Fight verification for Bellman & DP."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import solve_mdp


class TestBossFightDP(unittest.TestCase):
    def test_solve_3state_mdp(self):
        # 3-state line: 0 <-> 1 -> 2(goal)
        P = np.zeros((3, 2, 3))
        R = np.zeros((3, 2, 3))
        # Action 0 = left, Action 1 = right
        P[0, 0, 0], P[0, 1, 1] = 1.0, 1.0
        R[0, 0, 0], R[0, 1, 1] = -1.0, -1.0
        P[1, 0, 0], P[1, 1, 2] = 1.0, 1.0
        R[1, 0, 0], R[1, 1, 2] = -1.0, 10.0
        P[2, :, 2] = 1.0
        try:
            V, pi = solve_mdp(P, R, gamma=0.9)
        except NotImplementedError:
            self.skipTest("Boss fight DP starter not implemented yet")
        self.assertAlmostEqual(float(V[1]), 10.0, places=4)
        self.assertAlmostEqual(float(V[0]), 8.0, places=4)
        self.assertEqual(int(pi[0]), 1)
        self.assertEqual(int(pi[1]), 1)


if __name__ == "__main__":
    unittest.main()

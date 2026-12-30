"""Quest 01 tests: epsilon-greedy, UCB1, and regret comparison."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import run_epsilon_greedy, run_ucb1
from src.real_tool import benchmark_bandits


class TestBanditsQuest(unittest.TestCase):
    def test_ucb1_identifies_best_arm(self):
        means = np.array([0.1, 0.4, 1.5, 0.2])
        Q, _ = run_ucb1(means, steps=400, seed=0)
        self.assertEqual(int(np.argmax(Q)), 2)

    def test_eps_greedy_learns_best_arm(self):
        means = np.array([0.0, 1.5, 0.3])
        Q, _ = run_epsilon_greedy(means, steps=400, eps=0.1, seed=0)
        self.assertEqual(int(np.argmax(Q)), 1)

    def test_ucb1_beats_pure_greedy_on_average_regret(self):
        greedy_r, _, ucb_r = benchmark_bandits(steps=400, n_seeds=15)
        self.assertLess(ucb_r[-1], greedy_r[-1])


if __name__ == "__main__":
    unittest.main()

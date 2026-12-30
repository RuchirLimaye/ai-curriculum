"""Quest 04 tests: Q-learning greedy path, SARSA online safety, and CliffWalking."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import CliffWalking, train_q_learning, train_sarsa
from src.real_tool import compare_q_and_sarsa


class TestQLearningSarsaQuest(unittest.TestCase):
    def test_q_learning_finds_greedy_path(self):
        Q, _ = train_q_learning(episodes=350, seed=42)
        env = CliffWalking()
        s = env.reset()
        steps = 0
        for _ in range(30):
            s, _, done = env.step(int(np.argmax(Q[s])))
            steps += 1
            if done:
                break
        self.assertEqual(steps, 13)  # Optimal greedy path length on 4x12 CliffWalking

    def test_sarsa_achieves_higher_online_return_than_q_learning(self):
        q_rets, s_rets = compare_q_and_sarsa(episodes=250, n_seeds=10)
        self.assertGreater(float(np.mean(s_rets[-50:])), float(np.mean(q_rets[-50:])))


if __name__ == "__main__":
    unittest.main()

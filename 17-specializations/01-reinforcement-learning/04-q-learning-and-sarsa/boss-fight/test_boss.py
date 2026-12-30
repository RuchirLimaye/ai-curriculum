"""Boss Fight verification for Q-Learning."""
import sys
import unittest
from pathlib import Path
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.scratch import CliffWalking
from starter import train_tabular_q


class TestBossFightQLearning(unittest.TestCase):
    def test_q_learning_boss(self):
        env = CliffWalking()
        try:
            Q = train_tabular_q(env, episodes=350)
        except NotImplementedError:
            self.skipTest("Boss fight Q-learning starter not implemented yet")
        s = env.reset()
        done = False
        steps = 0
        for _ in range(25):
            s, _, done = env.step(int(np.argmax(Q[s])))
            steps += 1
            if done:
                break
        self.assertTrue(done)
        self.assertLessEqual(steps, 15)


if __name__ == "__main__":
    unittest.main()

"""Boss Fight verification for Arcade A7 CartPole DQN."""
import sys
import unittest
from pathlib import Path
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from src.scratch import CartPoleEnv
from starter import train_cartpole_agent


class TestBossFightDQN(unittest.TestCase):
    def test_cartpole_dqn(self):
        env = CartPoleEnv(seed=42)
        try:
            policy_fn = train_cartpole_agent(env, episodes=120)
        except NotImplementedError:
            self.skipTest("Boss fight DQN starter not implemented yet")
        scores = []
        for _ in range(5):
            s = env.reset()
            total, done = 0.0, False
            while not done:
                s, r, done = env.step(policy_fn(s))
                total += r
            scores.append(total)
        self.assertGreaterEqual(float(np.mean(scores)), 120.0)


if __name__ == "__main__":
    unittest.main()

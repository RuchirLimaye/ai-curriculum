"""Quest 05 tests: ReplayBuffer, TD targets, and PyTorch DQN on CartPole."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import CartPoleEnv, ReplayBuffer, compute_td_targets
from src.real_tool import train_dqn_cartpole


class TestDQNQuest(unittest.TestCase):
    def test_replay_buffer_and_td_targets(self):
        buf = ReplayBuffer(capacity=10)
        for i in range(6):
            buf.push(np.ones(4) * i, i % 2, 1.0, np.ones(4) * (i + 1), i == 5)
        self.assertEqual(len(buf), 6)
        bs, ba, br, bns, bd = buf.sample(4)
        self.assertEqual(bs.shape, (4, 4))
        targets = compute_td_targets(np.array([1.0, 1.0]), np.array([[5.0, 6.0], [5.0, 6.0]]), np.array([0.0, 1.0]), gamma=0.99)
        self.assertAlmostEqual(float(targets[0]), 6.94, places=4)
        self.assertAlmostEqual(float(targets[1]), 1.0, places=4)

    def test_dqn_improves_cartpole_return(self):
        _, returns = train_dqn_cartpole(episodes=90, seed=42)
        self.assertGreater(float(np.mean(returns[-20:])), float(np.mean(returns[:15])))


if __name__ == "__main__":
    unittest.main()

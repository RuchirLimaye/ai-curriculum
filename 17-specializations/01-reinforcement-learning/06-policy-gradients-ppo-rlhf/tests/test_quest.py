"""Quest 06 tests: REINFORCE advantages, PPO clipping, RLHF KL penalty, and CartPole."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import compute_advantages, ppo_clipped_loss, rlhf_reward_with_kl
from src.real_tool import train_reinforce_cartpole


class TestPolicyGradientsQuest(unittest.TestCase):
    def test_ppo_clipping_caps_positive_advantage_gain(self):
        loss_at_12 = ppo_clipped_loss(np.array([1.2]), np.array([2.0]), eps_clip=0.2)
        loss_at_18 = ppo_clipped_loss(np.array([1.8]), np.array([2.0]), eps_clip=0.2)
        self.assertAlmostEqual(loss_at_12, -2.4, places=5)
        self.assertAlmostEqual(loss_at_18, -2.4, places=5)

    def test_advantages_zero_mean_and_rlhf_kl(self):
        adv = compute_advantages([1.0, 1.0, 1.0, 1.0], gamma=0.99)
        self.assertAlmostEqual(float(np.mean(adv)), 0.0, places=5)
        r = rlhf_reward_with_kl(np.array([2.0]), np.array([-1.0]), np.array([-3.0]), beta=0.2)
        self.assertAlmostEqual(float(r[0]), 1.6, places=5)

    def test_reinforce_learns_cartpole(self):
        _, returns = train_reinforce_cartpole(episodes=200, seed=42)
        self.assertGreater(float(np.mean(returns[-30:])), float(np.mean(returns[:20])))


if __name__ == "__main__":
    unittest.main()

"""Unit tests for 06-genai-llm/07-alignment-and-rlhf."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import dpo_loss, kl_penalized_reward, ppo_clipped_objective, reward_model_loss


class TestAlignmentQuest(unittest.TestCase):
    def test_reward_model_loss_decreases_when_chosen_higher(self):
        loss_good = reward_model_loss(np.array([3.0, 2.5]), np.array([0.0, -1.0]))
        loss_bad = reward_model_loss(np.array([0.0, -1.0]), np.array([3.0, 2.5]))
        self.assertLess(loss_good, loss_bad)
        self.assertGreater(loss_good, 0.0)

    def test_kl_penalized_reward_penalizes_divergence(self):
        rm = np.array([2.0, 2.0])
        r_no_kl = kl_penalized_reward(rm, np.array([-1.0, -1.0]), np.array([-1.0, -1.0]), beta=0.2)
        r_high_kl = kl_penalized_reward(rm, np.array([-0.2, -0.2]), np.array([-2.2, -2.2]), beta=0.2)
        self.assertTrue(np.allclose(r_no_kl, np.array([2.0, 2.0])))
        self.assertTrue(np.allclose(r_high_kl, np.array([1.6, 1.6])))

    def test_ppo_clipped_objective_bounds_positive_advantage(self):
        # ratio=2.0 with positive advantage=1.0 should be clipped to 1+eps=1.2
        obj = ppo_clipped_objective(np.array([2.0]), np.array([1.0]), eps=0.2)
        self.assertAlmostEqual(obj, 1.2, places=6)

    def test_dpo_loss_prefers_higher_chosen_margin(self):
        loss_aligned = dpo_loss(
            log_pi_w=np.array([-1.0]),
            log_ref_w=np.array([-2.0]),
            log_pi_l=np.array([-3.0]),
            log_ref_l=np.array([-2.0]),
            beta=0.5,
        )
        loss_misaligned = dpo_loss(
            log_pi_w=np.array([-3.0]),
            log_ref_w=np.array([-2.0]),
            log_pi_l=np.array([-1.0]),
            log_ref_l=np.array([-2.0]),
            beta=0.5,
        )
        self.assertLess(loss_aligned, loss_misaligned)


if __name__ == "__main__":
    unittest.main()

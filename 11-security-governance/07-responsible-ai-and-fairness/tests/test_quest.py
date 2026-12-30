"""Quest 07 tests: Demographic Parity, Equalized Odds, and FGSM adversarial sign step."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    adversarial_sign_step,
    demographic_parity_diff,
    equalized_odds_diff,
)


class TestResponsibleAIQuest(unittest.TestCase):
    def test_demographic_parity_perfect_vs_biased(self):
        # Group 0: 50% positive, Group 1: 50% positive -> diff = 0.0
        self.assertAlmostEqual(
            demographic_parity_diff([1, 0, 1, 0], [0, 0, 1, 1]), 0.0
        )
        # Group 0: 100% positive, Group 1: 0% positive -> diff = 1.0
        self.assertAlmostEqual(
            demographic_parity_diff([1, 1, 0, 0], [0, 0, 1, 1]), 1.0
        )

    def test_equalized_odds_catches_hidden_disparity(self):
        # Unplugged example: Demographic Parity is 0.0, but Equalized Odds is 0.5
        y_true = [1, 1, 0, 0, 1, 1, 0, 0]
        y_pred = [1, 1, 0, 0, 1, 0, 1, 0]
        groups = [0, 0, 0, 0, 1, 1, 1, 1]

        self.assertAlmostEqual(demographic_parity_diff(y_pred, groups), 0.0)
        self.assertAlmostEqual(equalized_odds_diff(y_true, y_pred, groups), 0.5)

    def test_equalized_odds_zero_when_tpr_and_fpr_match(self):
        y_true = [1, 1, 0, 0, 1, 1, 0, 0]
        y_pred = [1, 0, 0, 0, 1, 0, 0, 0]
        groups = ["A", "A", "A", "A", "B", "B", "B", "B"]
        self.assertAlmostEqual(equalized_odds_diff(y_true, y_pred, groups), 0.0)

    def test_adversarial_sign_step_and_clipping(self):
        x = [0.5, 0.95, 0.05]
        grad = [-0.2, 3.0, -4.0]
        x_adv = adversarial_sign_step(x, grad, eps=0.1, clip_min=0.0, clip_max=1.0)
        expected = np.array([0.4, 1.0, 0.0])
        self.assertTrue(np.allclose(x_adv, expected))


if __name__ == "__main__":
    unittest.main()

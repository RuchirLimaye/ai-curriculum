"""Unit tests for 08-computer-vision/05-segmentation-and-tracking."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import dice_score, kalman_1d_predict_update, mean_iou


class TestSegmentationAndTrackingQuest(unittest.TestCase):
    def test_dice_score_exact_partial_and_empty(self):
        gt = np.array([[1, 1], [0, 0]], dtype=bool)
        self.assertAlmostEqual(dice_score(gt, gt), 1.0, places=6)

        pred = np.array([[1, 0], [1, 0]], dtype=bool)
        # intersection = 1, |pred| = 2, |gt| = 2 -> 2*1 / 4 = 0.5
        self.assertAlmostEqual(dice_score(pred, gt), 0.5, places=6)

        empty = np.zeros((2, 2), dtype=bool)
        self.assertAlmostEqual(dice_score(empty, empty), 1.0, places=6)

    def test_mean_iou_multiclass(self):
        gt = np.array([[0, 0], [1, 2]])
        pred = np.array([[0, 1], [1, 2]])
        # class 0: inter=1, union=2 -> 0.5
        # class 1: inter=1, union=2 -> 0.5
        # class 2: inter=1, union=1 -> 1.0
        # mean = (0.5 + 0.5 + 1.0) / 3 = 2/3
        self.assertAlmostEqual(mean_iou(pred, gt, num_classes=3), 2.0 / 3.0, places=6)

    def test_kalman_1d_predict_update_moves_toward_measurement(self):
        state = np.array([10.0, 2.0])
        cov = np.eye(2) * 1.0
        # Predicted position is 10 + 2*1 = 12.0; measurement is 12.4
        upd_state, upd_cov = kalman_1d_predict_update(
            state, cov, measurement=12.4, dt=1.0, process_noise=0.0, meas_noise=0.5
        )
        self.assertGreater(upd_state[0], 12.0)
        self.assertLess(upd_state[0], 12.4)
        self.assertGreater(upd_state[1], 2.0)
        # Posterior position variance should shrink below prior predicted variance
        self.assertLess(upd_cov[0, 0], 2.0)


if __name__ == "__main__":
    unittest.main()

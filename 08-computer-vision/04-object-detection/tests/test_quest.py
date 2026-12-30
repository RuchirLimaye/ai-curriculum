"""Unit tests for 08-computer-vision/04-object-detection."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import compute_iou, focal_loss, nms


class TestObjectDetectionQuest(unittest.TestCase):
    def test_iou_exact_and_disjoint(self):
        a = np.array([0, 0, 10, 10])
        b = np.array([5, 0, 15, 10])
        # intersection=5*10=50, union=100+100-50=150 -> 1/3
        self.assertAlmostEqual(compute_iou(a, b), 1.0 / 3.0, places=6)
        self.assertEqual(compute_iou(a, np.array([20, 20, 30, 30])), 0.0)

    def test_nms_suppresses_duplicates_keeps_distinct(self):
        boxes = np.array([
            [0, 0, 10, 10],
            [1, 1, 11, 11],   # high overlap with box 0
            [50, 50, 60, 60], # separate object
        ], dtype=float)
        scores = np.array([0.9, 0.75, 0.8])
        kept = nms(boxes, scores, iou_threshold=0.5)
        self.assertEqual(kept, [0, 2])

    def test_focal_loss_downweights_easy_examples(self):
        easy_neg = focal_loss(np.array([0.05]), np.array([0.0]), alpha=0.5, gamma=2.0)
        bce_neg = focal_loss(np.array([0.05]), np.array([0.0]), alpha=0.5, gamma=0.0)
        self.assertLess(easy_neg, bce_neg * 0.05)


if __name__ == "__main__":
    unittest.main()

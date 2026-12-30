"""Unit tests for 08-computer-vision/07-vision-evaluation."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import compute_ap50, precision_recall_curve


class TestVisionEvaluationQuest(unittest.TestCase):
    def test_perfect_detections_yield_ap_one(self):
        gt = np.array([[0, 0, 10, 10], [20, 20, 30, 30]], dtype=float)
        preds = np.array([[0, 0, 10, 10], [20, 20, 30, 30]], dtype=float)
        scores = np.array([0.95, 0.85], dtype=float)
        prec, rec = precision_recall_curve(preds, scores, gt, iou_threshold=0.5)
        np.testing.assert_allclose(prec, [1.0, 1.0])
        np.testing.assert_allclose(rec, [0.5, 1.0])
        self.assertAlmostEqual(compute_ap50(preds, scores, gt), 1.0, places=6)

    def test_duplicate_detection_is_false_positive(self):
        gt = np.array([[0, 0, 10, 10]], dtype=float)
        preds = np.array([[0, 0, 10, 10], [1, 1, 10, 10]], dtype=float)
        scores = np.array([0.9, 0.8], dtype=float)
        prec, rec = precision_recall_curve(preds, scores, gt, iou_threshold=0.5)
        # First is TP (p=1.0, r=1.0), second is duplicate FP (p=0.5, r=1.0)
        np.testing.assert_allclose(prec, [1.0, 0.5])
        np.testing.assert_allclose(rec, [1.0, 1.0])
        self.assertAlmostEqual(compute_ap50(preds, scores, gt), 1.0, places=6)

    def test_fp_before_tp_lowers_ap(self):
        gt = np.array([[0, 0, 10, 10]], dtype=float)
        preds = np.array([[50, 50, 60, 60], [0, 0, 10, 10]], dtype=float)
        scores = np.array([0.95, 0.60], dtype=float)
        # Rank 1: FP (p=0, r=0), Rank 2: TP (p=0.5, r=1.0) -> AP = 0.5
        self.assertAlmostEqual(compute_ap50(preds, scores, gt), 0.5, places=6)

    def test_empty_predictions(self):
        gt = np.array([[0, 0, 10, 10]], dtype=float)
        preds = np.empty((0, 4), dtype=float)
        scores = np.empty((0,), dtype=float)
        self.assertEqual(compute_ap50(preds, scores, gt), 0.0)


if __name__ == "__main__":
    unittest.main()

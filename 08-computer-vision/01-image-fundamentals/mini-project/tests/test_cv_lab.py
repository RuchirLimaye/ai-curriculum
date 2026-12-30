from __future__ import annotations

import unittest

from cv_lab import (
    Detection,
    SampleRecord,
    bgr_to_rgb,
    class_imbalance_report,
    compute_ap50,
    compute_iou,
    confusion_matrix,
    find_group_leakage,
    hwc_to_chw_normalized,
    inverse_letterbox_box,
    letterbox_box,
    macro_f1,
    non_max_suppression,
)


class TestCVLab(unittest.TestCase):
    def test_bgr_to_rgb_and_chw_normalization(self) -> None:
        # 1x2 BGR image: pixel0=(B=10, G=20, R=255), pixel1=(0, 128, 0)
        bgr = [[[10, 20, 255], [0, 128, 0]]]
        rgb = bgr_to_rgb(bgr)
        self.assertEqual(rgb[0][0], [255, 20, 10])
        chw = hwc_to_chw_normalized(rgb)
        self.assertEqual(len(chw), 3)  # C
        self.assertEqual(len(chw[0]), 1)  # H
        self.assertEqual(len(chw[0][0]), 2)  # W
        self.assertAlmostEqual(chw[0][0][0], 1.0)

    def test_letterbox_preserves_aspect_ratio(self) -> None:
        # 200x100 image -> 100x100 square: scale=0.5, pad_x=0, pad_y=25
        scaled = letterbox_box((20, 10, 120, 90), src_w=200, src_h=100, dst_size=100)
        self.assertEqual(scaled, (10.0, 30.0, 60.0, 70.0))
        restored = inverse_letterbox_box(scaled, src_w=200, src_h=100, dst_size=100)
        self.assertEqual(restored, (20.0, 10.0, 120.0, 90.0))

    def test_compute_ap50(self) -> None:
        gts = [(0.0, 0.0, 10.0, 10.0)]
        preds = [Detection((0.0, 0.0, 10.0, 10.0), 0.9, "helmet")]
        self.assertEqual(compute_ap50(preds, gts), 1.0)

    def test_iou_and_nms_suppress_duplicates(self) -> None:
        iou = compute_iou((0, 0, 10, 10), (5, 5, 15, 15))
        self.assertAlmostEqual(iou, 25.0 / 175.0)

        dets = [
            Detection((0, 0, 10, 10), score=0.95, label="helmet"),
            Detection((1, 1, 10, 10), score=0.80, label="helmet"),  # high overlap -> drop
            Detection((20, 20, 30, 30), score=0.70, label="vest"),
        ]
        kept = non_max_suppression(dets, iou_threshold=0.5)
        self.assertEqual(len(kept), 2)
        self.assertEqual(kept[0].score, 0.95)
        self.assertEqual(kept[1].label, "vest")

    def test_macro_f1_catches_minority_class_failure(self) -> None:
        y_true = ["ok"] * 9 + ["defect"]
        y_pred = ["ok"] * 10  # 90% accuracy, 0% defect recall
        score = macro_f1(y_true, y_pred, labels=("ok", "defect"))
        self.assertLess(score, 0.5)
        cm = confusion_matrix(y_true, y_pred, labels=("ok", "defect"))
        self.assertEqual(cm["defect"]["ok"], 1)

    def test_imbalance_and_group_leakage_checks(self) -> None:
        train = [
            SampleRecord("s1", "cam_1", "ok"),
            SampleRecord("s2", "cam_1", "ok"),
            SampleRecord("s3", "cam_2", "defect"),
        ]
        val_leaky = [SampleRecord("s4", "cam_1", "ok")]
        val_clean = [SampleRecord("s5", "cam_3", "defect")]
        self.assertEqual(find_group_leakage(train, val_leaky), {"cam_1"})
        self.assertEqual(find_group_leakage(train, val_clean), set())

        ratios = class_imbalance_report(train)
        self.assertAlmostEqual(ratios["ok"], 2 / 3)
        self.assertAlmostEqual(ratios["defect"], 1 / 3)


if __name__ == "__main__":
    unittest.main()

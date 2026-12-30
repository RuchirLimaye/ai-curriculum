"""Unit tests for 08-computer-vision/01-image-fundamentals."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    bgr_to_rgb,
    chw_to_hwc,
    compute_letterbox_params,
    hwc_to_chw,
    intensity_histogram,
    rgb_to_grayscale,
)


class TestImageFundamentalsQuest(unittest.TestCase):
    def test_layout_roundtrip_and_bgr_rgb(self):
        img = np.arange(24, dtype=np.uint8).reshape(2, 4, 3)
        chw = hwc_to_chw(img)
        self.assertEqual(chw.shape, (3, 2, 4))
        self.assertTrue(np.array_equal(chw_to_hwc(chw), img))

        rgb = bgr_to_rgb(img)
        self.assertTrue(np.array_equal(rgb[..., 0], img[..., 2]))

    def test_grayscale_luminance(self):
        white = np.full((2, 2, 3), 100.0)
        gray = rgb_to_grayscale(white)
        self.assertTrue(np.allclose(gray, 100.0))

    def test_letterbox_preserves_aspect_ratio(self):
        params = compute_letterbox_params(src_h=1080, src_w=1920, target_h=640, target_w=640)
        self.assertAlmostEqual(params["scale"], 640 / 1920)
        self.assertEqual(params["new_w"], 640)
        self.assertEqual(params["new_h"], 360)
        top, bottom, left, right = params["pad"]
        self.assertEqual(top + bottom + params["new_h"], 640)
        self.assertEqual(left + right + params["new_w"], 640)

    def test_histogram_sums_to_pixel_count(self):
        gray = np.array([[0, 10], [255, 10]], dtype=np.uint8)
        hist = intensity_histogram(gray, bins=256)
        self.assertEqual(int(hist.sum()), 4)
        self.assertEqual(int(hist[10]), 2)


if __name__ == "__main__":
    unittest.main()

"""Unit tests for 08-computer-vision/02-image-processing."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import conv2d, conv_output_size, sobel_edge_magnitude


class TestImageProcessingQuest(unittest.TestCase):
    def test_conv_output_size_formula(self):
        self.assertEqual(conv_output_size(32, kernel=3, padding=1, stride=1), 32)
        self.assertEqual(conv_output_size(32, kernel=3, padding=0, stride=2), 15)

    def test_identity_and_blur_conv2d(self):
        img = np.arange(16, dtype=float).reshape(4, 4)
        identity = np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]], dtype=float)
        out = conv2d(img, identity, padding=1, stride=1)
        self.assertTrue(np.allclose(out, img))

        constant = np.full((5, 5), 10.0)
        box = np.full((3, 3), 1.0 / 9.0)
        blurred = conv2d(constant, box, padding=0, stride=1)
        self.assertEqual(blurred.shape, (3, 3))
        self.assertTrue(np.allclose(blurred, 10.0))

    def test_sobel_detects_step_edge(self):
        img = np.zeros((6, 6), dtype=float)
        img[:, 3:] = 100.0
        mag = sobel_edge_magnitude(img)
        # Edge response should peak along columns 2 and 3, and be 0 on far left/right
        self.assertGreater(mag[3, 2], 100.0)
        self.assertAlmostEqual(mag[3, 0], 0.0)


if __name__ == "__main__":
    unittest.main()

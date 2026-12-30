"""Quest 04 tests: 2D conv output shape, maxpool, and nn.Conv2d agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import conv2d_scratch, maxpool2d_scratch, conv_output_size
from src.real_tool import torch_conv2d


class TestCNNQuest(unittest.TestCase):
    def test_output_size_formula(self):
        self.assertEqual(conv_output_size(8, kernel=3, stride=1, padding=1), 8)
        self.assertEqual(conv_output_size(4, kernel=3, stride=1, padding=0), 2)
        self.assertEqual(conv_output_size(8, kernel=2, stride=2, padding=0), 4)

    def test_conv2d_matches_pytorch(self):
        rng = np.random.default_rng(5)
        x = rng.normal(size=(2, 3, 7, 7))
        w = rng.normal(size=(4, 3, 3, 3))
        b = rng.normal(size=(4,))

        for stride, padding in [(1, 0), (1, 1), (2, 1)]:
            out_s = conv2d_scratch(x, w, b, stride=stride, padding=padding)
            out_t = torch_conv2d(x, w, b, stride=stride, padding=padding)
            self.assertEqual(out_s.shape, out_t.shape)
            self.assertTrue(np.allclose(out_s, out_t, atol=1e-6))

    def test_maxpool2d_scratch(self):
        x = np.array([[[[1.0, 3.0, 2.0, 4.0],
                        [5.0, 2.0, 6.0, 1.0],
                        [0.0, 9.0, 1.0, 2.0],
                        [3.0, 4.0, 8.0, 7.0]]]])
        pooled = maxpool2d_scratch(x, kernel_size=2, stride=2)
        expected = np.array([[[[5.0, 6.0], [9.0, 8.0]]]])
        self.assertTrue(np.array_equal(pooled, expected))


if __name__ == "__main__":
    unittest.main()

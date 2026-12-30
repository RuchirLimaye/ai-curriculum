"""Quest 10 tests: INT8 symmetric quantization, dequantization bound, pruning, and PyTorch Linear."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    quantize_int8_symmetric,
    dequantize_int8_symmetric,
    quantization_snr_db,
    magnitude_prune,
)
from src.real_tool import quantized_linear_comparison


class TestCompressionQuest(unittest.TestCase):
    def test_int8_symmetric_quantization_bound(self):
        rng = np.random.default_rng(11)
        w = rng.normal(0.0, 1.0, size=(64, 64))
        q, scale = quantize_int8_symmetric(w)
        self.assertEqual(q.dtype, np.int8)
        self.assertLessEqual(int(np.max(np.abs(q))), 127)

        w_hat = dequantize_int8_symmetric(q, scale)
        max_err = float(np.max(np.abs(w - w_hat)))
        self.assertLessEqual(max_err, scale / 2.0 + 1e-12)
        self.assertGreater(quantization_snr_db(w, w_hat), 35.0)

    def test_pytorch_linear_int8_agreement(self):
        rng = np.random.default_rng(3)
        x = rng.normal(size=(8, 32))
        w = rng.normal(0.0, 0.5, size=(16, 32))
        y_fp, y_q, mse = quantized_linear_comparison(x, w, num_bits=8)
        self.assertEqual(y_fp.shape, y_q.shape)
        self.assertLess(mse, 1e-3)

    def test_magnitude_prune_sparsity(self):
        w = np.arange(1, 101, dtype=float)
        pruned = magnitude_prune(w, sparsity=0.5)
        self.assertAlmostEqual(float(np.mean(pruned == 0.0)), 0.5, places=2)


if __name__ == "__main__":
    unittest.main()

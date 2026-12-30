"""Boss Fight verification for Per-Channel INT8 Quantization."""
import sys
import unittest
from pathlib import Path
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.scratch import quantize_int8_symmetric, dequantize_int8_symmetric
from starter import per_channel_int8_quantize


class TestBossFightCompression(unittest.TestCase):
    def test_per_channel_beats_per_tensor_on_outliers(self):
        rng = np.random.default_rng(42)
        w = rng.normal(0.0, 0.2, size=(16, 64))
        w[0, 0] = 25.0  # extreme outlier in row 0

        qt, st = quantize_int8_symmetric(w)
        mse_tensor = float(np.mean((w - dequantize_int8_symmetric(qt, st)) ** 2))

        try:
            qc, sc = per_channel_int8_quantize(w)
        except NotImplementedError:
            self.skipTest("Boss fight compression starter not implemented yet")

        self.assertEqual(qc.dtype, np.int8)
        w_hat_c = qc.astype(np.float64) * sc
        mse_channel = float(np.mean((w - w_hat_c) ** 2))
        self.assertLess(mse_channel, 0.1 * mse_tensor)


if __name__ == "__main__":
    unittest.main()

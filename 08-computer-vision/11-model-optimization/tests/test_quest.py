"""Unit tests for 08-computer-vision/11-model-optimization."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    dequantize_int8_symmetric,
    quantize_int8_symmetric,
    throughput_calculator,
)


class TestModelOptimizationQuest(unittest.TestCase):
    def test_int8_symmetric_quantization_roundtrip(self):
        x = np.array([-12.7, -3.45, 0.0, 6.35, 12.7], dtype=np.float32)
        q, scale = quantize_int8_symmetric(x)
        self.assertEqual(q.dtype, np.int8)
        self.assertAlmostEqual(scale, 0.1, places=6)
        self.assertEqual(int(q[0]), -127)
        self.assertEqual(int(q[4]), 127)

        recon = dequantize_int8_symmetric(q, scale)
        max_err = float(np.max(np.abs(x - recon)))
        self.assertLessEqual(max_err, scale * 0.5 + 1e-5)

    def test_int8_zero_tensor_edge_case(self):
        zeros = np.zeros((2, 3), dtype=np.float32)
        q, scale = quantize_int8_symmetric(zeros)
        self.assertEqual(scale, 1.0)
        self.assertTrue(np.all(q == 0))

    def test_throughput_calculator(self):
        stats = throughput_calculator(latency_ms=10.0, batch_size=4, num_streams=8)
        # 4 frames / 10 ms = 400 FPS total -> 50 FPS per stream
        self.assertAlmostEqual(stats["total_fps"], 400.0, places=6)
        self.assertAlmostEqual(stats["fps_per_stream"], 50.0, places=6)
        self.assertAlmostEqual(stats["latency_per_frame_ms"], 2.5, places=6)
        self.assertGreater(stats["headroom_30fps"], 1.0)


if __name__ == "__main__":
    unittest.main()

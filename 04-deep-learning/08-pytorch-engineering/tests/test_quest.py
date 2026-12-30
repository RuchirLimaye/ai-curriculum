"""Quest 08 tests: grad accumulation, clip_grad_norm_, and FP16 loss scaling."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch
import torch.nn as nn

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import accumulate_microbatch_grads, clip_grad_norm_scratch, simulate_fp16_loss_scaling
from src.real_tool import compare_full_vs_accumulated_pytorch


class TestPyTorchEngineeringQuest(unittest.TestCase):
    def test_gradient_accumulation_equals_full_batch(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(16, 4))
        y = rng.normal(size=(16, 1))
        full_g, acc_g = compare_full_vs_accumulated_pytorch(X, y, micro_batches=4)
        for fg, ag in zip(full_g, acc_g):
            self.assertTrue(np.allclose(fg, ag, atol=1e-7))

    def test_clip_grad_norm_matches_pytorch(self):
        rng = np.random.default_rng(10)
        g1 = rng.normal(size=(3, 4))
        g2 = rng.normal(size=(4,))
        clipped_s, norm_s = clip_grad_norm_scratch([g1, g2], max_norm=1.0)

        p1 = torch.zeros(3, 4, dtype=torch.float64, requires_grad=True)
        p2 = torch.zeros(4, dtype=torch.float64, requires_grad=True)
        p1.grad = torch.tensor(g1, dtype=torch.float64)
        p2.grad = torch.tensor(g2, dtype=torch.float64)
        norm_t = float(nn.utils.clip_grad_norm_([p1, p2], max_norm=1.0).item())

        self.assertAlmostEqual(norm_s, norm_t, places=6)
        self.assertTrue(np.allclose(clipped_s[0], p1.grad.numpy(), atol=1e-6))
        self.assertTrue(np.allclose(clipped_s[1], p2.grad.numpy(), atol=1e-6))

    def test_fp16_loss_scaling_prevents_underflow(self):
        unscaled, scaled = simulate_fp16_loss_scaling(1e-8, scale=4096.0)
        self.assertEqual(unscaled, 0.0)
        self.assertGreater(scaled, 0.0)


if __name__ == "__main__":
    unittest.main()

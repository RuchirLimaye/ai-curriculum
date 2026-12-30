"""Quest 03 tests: Adam, LayerNorm, RMSNorm, and He/Xavier initialization."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch
import torch.nn as nn

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import adam_step, he_init, layer_norm, rms_norm
from src.real_tool import torch_adam_step, torch_layer_norm


class TestOptimizationQuest(unittest.TestCase):
    def test_adam_step_matches_pytorch(self):
        rng = np.random.default_rng(7)
        w = rng.normal(size=(4, 3))
        g = rng.normal(size=(4, 3))
        m = np.zeros_like(w)
        v = np.zeros_like(w)

        w_s, _, _ = adam_step(w, g, m, v, t=1, lr=1e-2)
        w_t = torch_adam_step(w, g, lr=1e-2)
        self.assertTrue(np.allclose(w_s, w_t, atol=1e-7))

    def test_layer_norm_matches_pytorch(self):
        rng = np.random.default_rng(12)
        x = rng.normal(size=(5, 8))
        gamma = rng.uniform(0.5, 1.5, size=(8,))
        beta = rng.normal(size=(8,))

        y_s = layer_norm(x, gamma, beta, eps=1e-5)
        y_t = torch_layer_norm(x, gamma, beta, eps=1e-5)
        self.assertTrue(np.allclose(y_s, y_t, atol=1e-7))

    def test_rms_norm_matches_pytorch(self):
        rng = np.random.default_rng(19)
        x = rng.normal(size=(4, 6))
        gamma = rng.uniform(0.5, 1.5, size=(6,))

        y_s = rms_norm(x, gamma, eps=1e-6)
        rn = nn.RMSNorm(6, eps=1e-6, dtype=torch.float64)
        with torch.no_grad():
            rn.weight.copy_(torch.tensor(gamma, dtype=torch.float64))
        y_t = rn(torch.tensor(x, dtype=torch.float64)).detach().numpy()
        self.assertTrue(np.allclose(y_s, y_t, atol=1e-7))

    def test_he_init_preserves_relu_variance(self):
        x = np.random.default_rng(0).normal(0, 1.0, size=(512, 256))
        for i in range(6):
            W = he_init(256, 256, seed=i + 1)
            x = np.maximum(0.0, x @ W)
        var = float(np.mean(x ** 2))
        self.assertGreater(var, 0.2)
        self.assertLess(var, 5.0)


if __name__ == "__main__":
    unittest.main()

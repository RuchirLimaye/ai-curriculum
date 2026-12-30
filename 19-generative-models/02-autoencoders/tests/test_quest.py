"""Quest 02 tests: NumPy denoising AE and PyTorch DenoisingAE."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import train_denoising_ae_scratch, ae_forward_and_loss
from src.real_tool import train_torch_dae


class TestAutoencodersQuest(unittest.TestCase):
    def test_scratch_dae_reduces_loss(self):
        rng = np.random.default_rng(7)
        t = np.linspace(-1, 1, 80)[:, None]
        X_clean = np.hstack([t, 0.5 * t, -0.5 * t, t ** 2])
        params, losses = train_denoising_ae_scratch(X_clean, noise_std=0.25, bottleneck=2, steps=600)
        self.assertLess(losses[-1], losses[0])
        noisy = X_clean + rng.normal(0, 0.25, size=X_clean.shape)
        denoised_loss, _ = ae_forward_and_loss(noisy, X_clean, *params)
        raw_mse = float(np.mean((noisy - X_clean) ** 2))
        self.assertLess(denoised_loss, raw_mse)

    def test_torch_dae_denoises_digits(self):
        model, X_t, losses = train_torch_dae(epochs=120)
        self.assertLess(losses[-1], losses[0])
        noisy = torch.clamp(X_t[:20] + 0.25 * torch.randn_like(X_t[:20]), 0.0, 1.0)
        with torch.no_grad():
            recon = model(noisy)
        self.assertLess(float(torch.mean((recon - X_t[:20]) ** 2)), float(torch.mean((noisy - X_t[:20]) ** 2)))


if __name__ == "__main__":
    unittest.main()

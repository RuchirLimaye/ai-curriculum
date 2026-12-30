"""Quest 03 tests: KL divergence, reparameterization, ELBO, and PyTorch VAE."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import reparameterize, kl_divergence_gaussian, elbo_loss
from src.real_tool import train_torch_vae


class TestVAEQuest(unittest.TestCase):
    def test_kl_is_zero_at_standard_normal(self):
        mu = np.zeros((4, 3))
        log_var = np.zeros((4, 3))
        self.assertAlmostEqual(kl_divergence_gaussian(mu, log_var), 0.0, places=6)

    def test_reparameterize_and_elbo(self):
        mu = np.array([[1.0, 0.0]])
        log_var = np.array([[0.0, 0.0]])
        eps = np.array([[0.5, -0.5]])
        z = reparameterize(mu, log_var, eps)
        self.assertTrue(np.allclose(z, [[1.5, -0.5]]))
        total, recon, kl = elbo_loss(np.zeros((1, 2)), np.zeros((1, 2)), mu, log_var)
        self.assertAlmostEqual(recon, 0.0, places=6)
        self.assertAlmostEqual(kl, 0.5, places=6)
        self.assertAlmostEqual(total, 0.5, places=6)

    def test_torch_vae_loss_decreases_and_decodes_grid(self):
        model, losses = train_torch_vae(epochs=35)
        self.assertLess(losses[-1], losses[0])
        with torch.no_grad():
            img = model.dec(torch.tensor([[0.0, 0.0]]))
        self.assertEqual(img.shape, (1, 64))


if __name__ == "__main__":
    unittest.main()

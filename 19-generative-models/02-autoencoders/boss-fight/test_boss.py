"""Boss Fight verification for Denoising Autoencoder."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_and_denoise


class TestBossFightAE(unittest.TestCase):
    def test_denoising(self):
        rng = np.random.default_rng(1)
        t = np.linspace(-1, 1, 100)[:, None]
        X_clean = np.hstack([t, -t, 0.5 * t, 0.2 * t])
        X_noisy_test = X_clean + rng.normal(0, 0.3, size=X_clean.shape)
        try:
            X_denoised = train_and_denoise(X_clean, X_noisy_test)
        except NotImplementedError:
            self.skipTest("Boss fight AE starter not implemented yet")
        noisy_mse = float(np.mean((X_noisy_test - X_clean) ** 2))
        recon_mse = float(np.mean((X_denoised - X_clean) ** 2))
        self.assertLess(recon_mse, 0.5 * noisy_mse)


if __name__ == "__main__":
    unittest.main()

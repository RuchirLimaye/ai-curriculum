"""Boss Fight verification for Diffusion Models."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import forward_and_reverse_check


class TestBossFightDDPM(unittest.TestCase):
    def test_forward_and_reverse(self):
        betas = np.linspace(0.02, 0.2, 10)
        alphas = 1.0 - betas
        alpha_bars = np.cumprod(alphas)
        x0 = np.array([[1.0, -2.0]])
        eps = np.array([[0.5, 0.5]])
        try:
            x_t, x_prev = forward_and_reverse_check(x0, 0, betas, alphas, alpha_bars, eps)
        except NotImplementedError:
            self.skipTest("Boss fight DDPM starter not implemented yet")
        self.assertEqual(x_t.shape, x0.shape)
        self.assertTrue(np.allclose(x_prev, x0, atol=1e-6))


if __name__ == "__main__":
    unittest.main()

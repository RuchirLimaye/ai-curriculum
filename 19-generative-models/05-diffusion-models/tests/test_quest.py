"""Quest 05 tests: DDPM schedule, forward/reverse steps, and PyTorch 2D DDPM."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import make_noise_schedule, q_sample, p_sample_step
from src.real_tool import train_2d_ddpm


class TestDiffusionQuest(unittest.TestCase):
    def test_schedule_and_forward_jump(self):
        betas, alphas, ab = make_noise_schedule(T=30, beta_start=1e-3, beta_end=0.2)
        self.assertTrue(np.all(np.diff(ab) < 0))
        x0 = np.array([[2.0, -1.0]])
        x_end = q_sample(x0, 29, ab, eps=np.zeros_like(x0))
        self.assertLess(float(np.linalg.norm(x_end)), float(np.linalg.norm(x0)))

    def test_reverse_step_recovers_mean_when_eps_exact(self):
        betas, alphas, ab = make_noise_schedule(T=10, beta_start=0.05, beta_end=0.2)
        x0 = np.array([[1.5, -0.5]])
        eps = np.array([[0.2, -0.4]])
        x_t = q_sample(x0, 0, ab, eps=eps)
        x_prev = p_sample_step(x_t, 0, eps, betas, alphas, ab)
        self.assertTrue(np.allclose(x_prev, x0, atol=1e-6))

    def test_torch_ddpm_loss_decreases(self):
        _, snaps, losses = train_2d_ddpm(T=25, steps=180)
        self.assertLess(losses[-1], losses[0])
        self.assertEqual(snaps[0].shape, (300, 2))


if __name__ == "__main__":
    unittest.main()

"""Quest 06 tests: finite-difference gradient check and scratch == PyTorch agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import canyon_loss_and_grad, run_sgd, run_momentum, run_adam
from src.real_tool import run_torch_sgd


class TestOptimizationQuest(unittest.TestCase):
    def test_gradient_matches_finite_difference(self):
        xy = np.array([1.7, -0.9])
        eps = 1e-6
        _, grad = canyon_loss_and_grad(xy, a=1.0, b=20.0)
        for i in range(2):
            e = np.zeros(2)
            e[i] = eps
            lp, _ = canyon_loss_and_grad(xy + e, a=1.0, b=20.0)
            lm, _ = canyon_loss_and_grad(xy - e, a=1.0, b=20.0)
            self.assertAlmostEqual(grad[i], (lp - lm) / (2 * eps), places=5)

    def test_scratch_sgd_matches_pytorch(self):
        x0 = np.array([4.0, 1.5])
        grad_fn = lambda xy: canyon_loss_and_grad(xy, a=1.0, b=20.0)[1]
        p_scratch = run_sgd(x0, grad_fn, lr=0.08, steps=30)
        p_torch = run_torch_sgd(x0, a=1.0, b=20.0, lr=0.08, steps=30)
        self.assertTrue(np.allclose(p_scratch, p_torch, atol=1e-6))

    def test_momentum_and_adam_converge_near_zero(self):
        x0 = np.array([4.0, 1.5])
        grad_fn = lambda xy: canyon_loss_and_grad(xy, a=1.0, b=20.0)[1]
        p_mom = run_momentum(x0, grad_fn, lr=0.05, beta=0.85, steps=80)
        p_adam = run_adam(x0, grad_fn, lr=0.25, steps=120)
        self.assertLess(np.linalg.norm(p_mom[-1]), 0.05)
        self.assertLess(np.linalg.norm(p_adam[-1]), 0.05)


if __name__ == "__main__":
    unittest.main()

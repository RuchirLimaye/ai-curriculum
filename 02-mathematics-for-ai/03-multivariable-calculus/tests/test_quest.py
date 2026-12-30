"""Quest 03 tests: finite-difference checks, Hessian classification, and PyTorch agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import numerical_gradient, numerical_hessian, classify_critical_point, two_layer_backprop
from src.real_tool import run_torch_two_layer


class TestMultivariableCalculusQuest(unittest.TestCase):
    def test_hessian_and_critical_point_classification(self):
        f_min = lambda xy: xy[0] ** 2 + 3.0 * xy[1] ** 2
        f_max = lambda xy: -(xy[0] ** 2 + 2.0 * xy[1] ** 2)
        f_sad = lambda xy: xy[0] ** 2 - xy[1] ** 2
        origin = np.array([0.0, 0.0])
        self.assertEqual(classify_critical_point(numerical_hessian(f_min, origin)), "minimum")
        self.assertEqual(classify_critical_point(numerical_hessian(f_max, origin)), "maximum")
        self.assertEqual(classify_critical_point(numerical_hessian(f_sad, origin)), "saddle")

        # Verify numerical Hessian against PyTorch functional hessian
        f_nl = lambda xy: xy[0] ** 3 - 2.0 * xy[0] * xy[1] + xy[1] ** 2
        pt = np.array([1.2, -0.5])
        H_scratch = numerical_hessian(f_nl, pt)
        H_torch = torch.autograd.functional.hessian(
            lambda t: t[0] ** 3 - 2.0 * t[0] * t[1] + t[1] ** 2,
            torch.tensor(pt, dtype=torch.float64),
        ).numpy()
        self.assertTrue(np.allclose(H_scratch, H_torch, atol=1e-5))

    def test_two_layer_backprop_matches_finite_diff_and_pytorch(self):
        rng = np.random.default_rng(12)
        X = rng.normal(size=(6, 3))
        y = rng.normal(size=(6, 2))
        W1 = rng.normal(size=(3, 4))
        b1 = rng.normal(size=(4,))
        W2 = rng.normal(size=(4, 2))
        b2 = rng.normal(size=(2,))

        loss_s, grads_s = two_layer_backprop(X, y, W1, b1, W2, b2)
        loss_t, grads_t = run_torch_two_layer(X, y, W1, b1, W2, b2)
        self.assertAlmostEqual(loss_s, loss_t, places=8)
        for k in grads_s:
            self.assertTrue(np.allclose(grads_s[k], grads_t[k], atol=1e-6))

        # Finite-difference check on W1
        fd_W1 = numerical_gradient(lambda w: two_layer_backprop(X, y, w, b1, W2, b2)[0], W1)
        self.assertTrue(np.allclose(grads_s["dW1"], fd_W1, atol=1e-5))


if __name__ == "__main__":
    unittest.main()

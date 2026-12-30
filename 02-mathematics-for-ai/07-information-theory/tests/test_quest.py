"""Quest 07 tests: Gibbs inequality, finite-diff CE gradient, and SciPy/PyTorch agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import entropy, cross_entropy, kl_divergence, softmax_cross_entropy_and_grad
from src.real_tool import scipy_entropy_and_kl, torch_softmax_ce_and_grad


class TestInformationTheoryQuest(unittest.TestCase):
    def test_gibbs_inequality_and_ce_identity(self):
        p = np.array([0.2, 0.5, 0.3])
        q = np.array([0.1, 0.6, 0.3])
        self.assertAlmostEqual(kl_divergence(p, p), 0.0, places=8)
        self.assertGreater(kl_divergence(p, q), 0.0)
        self.assertAlmostEqual(cross_entropy(p, q), entropy(p) + kl_divergence(p, q), places=7)

    def test_softmax_ce_grad_matches_finite_diff(self):
        logits = np.array([1.2, -0.5, 0.8])
        y = np.array([0.0, 0.0, 1.0])
        _, grad = softmax_cross_entropy_and_grad(logits, y)
        eps = 1e-6
        for i in range(logits.size):
            e = np.zeros_like(logits)
            e[i] = eps
            lp, _ = softmax_cross_entropy_and_grad(logits + e, y)
            lm, _ = softmax_cross_entropy_and_grad(logits - e, y)
            self.assertAlmostEqual(grad[i], (lp - lm) / (2.0 * eps), places=6)

    def test_scratch_matches_scipy_and_pytorch(self):
        p = np.array([0.25, 0.55, 0.20])
        q = np.array([0.30, 0.40, 0.30])
        h_sp, kl_sp = scipy_entropy_and_kl(p, q)
        self.assertAlmostEqual(entropy(p), h_sp, places=7)
        self.assertAlmostEqual(kl_divergence(p, q), kl_sp, places=7)

        logits = np.array([2.0, -1.0, 0.5])
        y = np.array([1.0, 0.0, 0.0])
        loss_s, grad_s = softmax_cross_entropy_and_grad(logits, y)
        loss_t, grad_t = torch_softmax_ce_and_grad(logits, y)
        self.assertAlmostEqual(loss_s, loss_t, places=7)
        self.assertTrue(np.allclose(grad_s, grad_t, atol=1e-7))


if __name__ == "__main__":
    unittest.main()

"""Quest 02 tests: finite-difference derivative checks and scratch == PyTorch agreement."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import sigmoid, sigmoid_grad, relu, relu_grad, central_diff, chain_rule_1d_mlp
from src.real_tool import run_torch_1d_mlp


class TestDifferentialCalculusQuest(unittest.TestCase):
    def test_activation_derivatives_match_finite_diff(self):
        for z in [-2.3, 0.4, 1.8]:
            self.assertAlmostEqual(float(sigmoid_grad(z)), central_diff(sigmoid, z), places=6)
            self.assertAlmostEqual(float(relu_grad(z)), central_diff(relu, z), places=6)

    def test_chain_rule_matches_finite_diff(self):
        params = dict(x=1.5, w1=-0.8, b1=0.3, w2=1.4, b2=-0.2, y_true=1.0)
        _, grads = chain_rule_1d_mlp(**params)
        for key in ["w1", "b1", "w2", "b2"]:
            def fn(val, k=key):
                p = dict(params)
                p[k] = val
                return chain_rule_1d_mlp(**p)[0]
            self.assertAlmostEqual(grads["d" + key], central_diff(fn, params[key]), places=6)

    def test_scratch_matches_pytorch_autograd(self):
        params = dict(x=1.5, w1=-0.8, b1=0.3, w2=1.4, b2=-0.2, y_true=1.0)
        loss_s, grads_s = chain_rule_1d_mlp(**params)
        loss_t, grads_t = run_torch_1d_mlp(**params)
        self.assertAlmostEqual(loss_s, loss_t, places=8)
        for k in grads_s:
            self.assertAlmostEqual(grads_s[k], grads_t[k], places=7)


if __name__ == "__main__":
    unittest.main()

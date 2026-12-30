"""Quest 02 tests: Value autograd, fan-out accumulation, finite diff, and PyTorch autograd."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import Value, micro_neuron_loss
from src.real_tool import torch_neuron_loss


class TestBackpropQuest(unittest.TestCase):
    def test_fanout_gradient_accumulation(self):
        # y = x * x + x => dy/dx = 2x + 1 = 7 at x = 3
        x = Value(3.0)
        y = x * x + x
        y.backward()
        self.assertAlmostEqual(y.data, 12.0, places=6)
        self.assertAlmostEqual(x.grad, 7.0, places=6)

    def test_complex_expression_matches_finite_diff(self):
        def f(a_val: float, b_val: float) -> Value:
            a, b = Value(a_val), Value(b_val)
            c = a + b
            d = a * b + b ** 3
            e = (c - d).tanh()
            return e, a, b

        out, a, b = f(1.2, -0.7)
        out.backward()

        eps = 1e-6
        op_a, _, _ = f(1.2 + eps, -0.7)
        om_a, _, _ = f(1.2 - eps, -0.7)
        self.assertAlmostEqual(a.grad, (op_a.data - om_a.data) / (2 * eps), places=5)

        op_b, _, _ = f(1.2, -0.7 + eps)
        om_b, _, _ = f(1.2, -0.7 - eps)
        self.assertAlmostEqual(b.grad, (op_b.data - om_b.data) / (2 * eps), places=5)

    def test_scratch_matches_pytorch_autograd(self):
        args = (2.0, -3.0, 0.5, -1.2, 0.4, 1.0)
        loss_s, grads_s = micro_neuron_loss(*args)
        loss_t, grads_t = torch_neuron_loss(*args)
        self.assertAlmostEqual(loss_s, loss_t, places=6)
        for k in grads_s:
            self.assertAlmostEqual(grads_s[k], grads_t[k], places=6)


if __name__ == "__main__":
    unittest.main()

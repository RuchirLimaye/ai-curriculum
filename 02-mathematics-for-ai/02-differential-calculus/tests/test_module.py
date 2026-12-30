import unittest
from code.fundamentals import sigmoid, sigmoid_grad, central_diff
from code.implementation import Scalar

class TestDiffCalc(unittest.TestCase):
    def test_sigmoid_grad_matches_numerical(self):
        for z in [-3.0, 0.0, 2.5]:
            self.assertAlmostEqual(sigmoid_grad(z), central_diff(sigmoid, z), places=7)

    def test_scalar_autodiff(self):
        x = Scalar(3.0)
        y = (x * x) + (x * 2.0)
        y.backward()
        self.assertAlmostEqual(x.grad, 8.0)

    def test_invalid_step(self):
        with self.assertRaises(ValueError):
            central_diff(sigmoid, 0.0, h=0.0)

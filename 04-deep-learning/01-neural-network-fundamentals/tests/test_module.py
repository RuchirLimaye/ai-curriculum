import unittest
from code.fundamentals import relu, gelu
from code.implementation import mlp_forward
class TestNNFund(unittest.TestCase):
    def test_activations_and_xor_mlp(self):
        self.assertEqual(relu(-2.0), 0.0)
        self.assertAlmostEqual(gelu(0.0), 0.0)
        # XOR with 2 hidden ReLU units: h1 = relu(x1+x2-0.5), h2 = relu(x1+x2-1.0), y = h1 - 2*h2
        layers = [([[1.0, 1.0], [1.0, 1.0]], [-0.5, -1.0]), ([[1.0], [-2.0]], [0.0])]
        self.assertGreater(mlp_forward([1.0, 0.0], layers)[0], 0.4)
        self.assertLess(mlp_forward([1.0, 1.0], layers)[0], 0.0)

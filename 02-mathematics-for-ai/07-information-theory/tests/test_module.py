import unittest
from code.fundamentals import entropy, cross_entropy, kl_divergence
from code.implementation import information_gain

class TestInfoTheory(unittest.TestCase):
    def test_gibbs_inequality(self):
        p = [0.5, 0.5]
        q = [0.9, 0.1]
        self.assertAlmostEqual(kl_divergence(p, p), 0.0)
        self.assertGreater(kl_divergence(p, q), 0.0)
        self.assertAlmostEqual(cross_entropy(p, q), entropy(p) + kl_divergence(p, q))

    def test_information_gain(self):
        ig = information_gain([1, 1, 0, 0], [1, 1], [0, 0])
        self.assertGreater(ig, 0.69)

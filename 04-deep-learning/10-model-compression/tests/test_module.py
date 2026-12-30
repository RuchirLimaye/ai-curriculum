import unittest
from code.fundamentals import magnitude_prune
from code.implementation import distillation_kl
class TestCompression(unittest.TestCase):
    def test_prune_and_kd(self):
        p = magnitude_prune([0.01, -0.5, 0.02, 0.8], 0.5)
        self.assertEqual(p.count(0.0), 2)
        self.assertAlmostEqual(distillation_kl([1.0, 0.0], [1.0, 0.0], 2.0), 0.0, places=6)

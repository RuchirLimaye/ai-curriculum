import unittest
from code.fundamentals import he_std
from code.implementation import layernorm, rmsnorm
class TestOptTrain(unittest.TestCase):
    def test_norms_and_init(self):
        self.assertAlmostEqual(he_std(512), 0.0625)
        ln = layernorm([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(ln), 0.0, places=6)
        rn = rmsnorm([3.0, 4.0])
        self.assertEqual(len(rn), 2)

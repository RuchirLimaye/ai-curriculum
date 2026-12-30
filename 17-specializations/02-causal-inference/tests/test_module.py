import unittest
from code.fundamentals import ate_ipw
from code.implementation import difference_in_means
class TestCausal(unittest.TestCase):
    def test_ipw_and_dim(self):
        self.assertAlmostEqual(ate_ipw([1, 0], [10.0, 4.0], [0.5, 0.5]), 6.0)
        self.assertAlmostEqual(difference_in_means([1, 0], [10.0, 4.0]), 6.0)

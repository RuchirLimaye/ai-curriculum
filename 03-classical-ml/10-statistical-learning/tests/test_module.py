import unittest
from code.fundamentals import hoeffding_bound
from code.implementation import min_samples_for_epsilon
class TestStatLearning(unittest.TestCase):
    def test_bounds(self):
        eps = hoeffding_bound(100, 1000, 0.05)
        self.assertLess(eps, 0.07)
        self.assertGreaterEqual(min_samples_for_epsilon(100, eps, 0.05), 999)

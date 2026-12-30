import unittest
from code.fundamentals import bernoulli_mle, mean_ci_95
from code.implementation import welch_t_stat

class TestStatInf(unittest.TestCase):
    def test_mle_and_ci(self):
        self.assertAlmostEqual(bernoulli_mle(7, 10), 0.7)
        mu, lo, hi = mean_ci_95([10.0, 12.0, 11.0, 9.0])
        self.assertAlmostEqual(mu, 10.5)
        self.assertTrue(lo < mu < hi)

    def test_welch_t(self):
        t = welch_t_stat([10.0, 11.0, 12.0], [1.0, 2.0, 3.0])
        self.assertGreater(t, 5.0)

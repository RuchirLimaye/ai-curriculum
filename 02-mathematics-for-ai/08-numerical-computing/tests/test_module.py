import unittest
from code.fundamentals import log_sum_exp, stable_softmax
from code.implementation import welford_mean_var

class TestNumericalComputing(unittest.TestCase):
    def test_large_and_tiny_logits_no_overflow(self):
        self.assertAlmostEqual(log_sum_exp([1000.0, 1001.0]), 1001.3132616875, places=6)
        self.assertAlmostEqual(sum(stable_softmax([-1000.0, -1000.0])), 1.0)
        self.assertAlmostEqual(stable_softmax([1000.0, 1000.0])[0], 0.5)

    def test_rejects_empty_and_nan_inf(self):
        for bad in [[], [1.0, float("nan")], [1.0, float("inf")], [float("-inf")]]:
            with self.assertRaises(ValueError):
                log_sum_exp(bad)
            with self.assertRaises(ValueError):
                stable_softmax(bad)

    def test_welford_stability(self):
        _, var = welford_mean_var([1e9 + 1.0, 1e9 + 2.0, 1e9 + 3.0])
        self.assertAlmostEqual(var, 1.0, places=6)

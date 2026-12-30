import unittest
from code.fundamentals import bayes_posterior, gaussian_pdf, poisson_pmf
from code.implementation import covariance

class TestProbTheory(unittest.TestCase):
    def test_base_rate_fallacy(self):
        self.assertAlmostEqual(bayes_posterior(0.01, 0.99, 0.01), 0.5, places=6)
        with self.assertRaises(ValueError):
            bayes_posterior(1.5, 0.5, 0.5)

    def test_gaussian_integral_approx_one(self):
        # Trapezoidal rule over [-6, 6]
        dx = 0.05
        xs = [-6.0 + i * dx for i in range(int(12.0 / dx) + 1)]
        ys = [gaussian_pdf(x, 0.0, 1.0) for x in xs]
        area = dx * (0.5 * ys[0] + sum(ys[1:-1]) + 0.5 * ys[-1])
        self.assertAlmostEqual(area, 1.0, places=5)
        with self.assertRaises(ValueError):
            gaussian_pdf(0.0, 0.0, 0.0)

    def test_poisson_sum_and_cov(self):
        total = sum(poisson_pmf(k, 2.5) for k in range(30))
        self.assertAlmostEqual(total, 1.0, places=7)
        self.assertAlmostEqual(covariance([1.0, 2.0, 3.0], [2.0, 4.0, 6.0]), 2.0)

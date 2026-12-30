import unittest
from code.implementation import covariance_matrix
class TestDimRed(unittest.TestCase):
    def test_cov_matrix(self):
        S = covariance_matrix([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]])
        self.assertAlmostEqual(S[0][0], 1.0)
        self.assertAlmostEqual(S[0][1], 2.0)
        self.assertAlmostEqual(S[1][1], 4.0)

import unittest
from code.fundamentals import fit_standardizer
from code.implementation import transform_standardizer
class TestFeatureEng(unittest.TestCase):
    def test_standardizer(self):
        mu, std = fit_standardizer([0.0, 2.0])
        self.assertEqual(transform_standardizer([4.0], mu, std), [3.0])

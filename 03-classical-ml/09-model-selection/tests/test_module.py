import unittest
from code.fundamentals import kfold_indices
from code.implementation import cross_validate_mean
class TestModelSelection(unittest.TestCase):
    def test_kfold(self):
        folds = kfold_indices(10, 5)
        self.assertEqual(len(folds), 5)
        self.assertGreaterEqual(cross_validate_mean([1.0]*10, 5), 0.0)

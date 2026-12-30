import unittest
from code.fundamentals import brier_score
from code.implementation import roc_auc_pairwise

class TestModelEval(unittest.TestCase):
    def test_roc_auc_ties_imbalance_and_invalid(self):
        self.assertAlmostEqual(roc_auc_pairwise([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]), 1.0)
        self.assertAlmostEqual(roc_auc_pairwise([0, 1], [0.5, 0.5]), 0.5)
        self.assertAlmostEqual(roc_auc_pairwise([0, 0, 0, 0, 1], [0.1, 0.2, 0.3, 0.4, 0.9]), 1.0)
        with self.assertRaises(ValueError):
            roc_auc_pairwise([1, 1, 1], [0.2, 0.5, 0.8])
        with self.assertRaises(ValueError):
            brier_score([], [])

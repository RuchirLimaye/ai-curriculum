import unittest
from code.fundamentals import gini_impurity
from code.implementation import best_stump_split
class TestTrees(unittest.TestCase):
    def test_gini_and_stump(self):
        self.assertAlmostEqual(gini_impurity([1, 1, 0, 0]), 0.5)
        self.assertAlmostEqual(gini_impurity([1, 1]), 0.0)
        thresh, gain = best_stump_split([1.0, 2.0, 5.0, 6.0], [0, 0, 1, 1])
        self.assertEqual(thresh, 2.0)
        self.assertAlmostEqual(gain, 0.5)

import unittest
from code.fundamentals import dice_from_counts
from code.implementation import average_precision_11pt
class TestVisionEval(unittest.TestCase):
    def test_dice_and_ap(self):
        self.assertAlmostEqual(dice_from_counts(4, 1, 1), 0.8)
        self.assertAlmostEqual(average_precision_11pt([1.0, 1.0], [0.5, 1.0]), 1.0)

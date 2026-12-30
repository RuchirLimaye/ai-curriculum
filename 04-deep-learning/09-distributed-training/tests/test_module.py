import unittest
from code.fundamentals import mixed_precision_adam_bytes
from code.implementation import pipeline_bubble_fraction
class TestDistTrain(unittest.TestCase):
    def test_zero_and_bubble(self):
        z0 = mixed_precision_adam_bytes(1_000_000, 8, 0)
        z3 = mixed_precision_adam_bytes(1_000_000, 8, 3)
        self.assertAlmostEqual(z0 / z3, 8.0)
        self.assertAlmostEqual(pipeline_bubble_fraction(4, 16), 3 / 19)

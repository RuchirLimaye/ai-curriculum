import unittest
from code.fundamentals import effective_batch_size
from code.implementation import scaled_accum_losses
class TestPyTorchEng(unittest.TestCase):
    def test_batch_and_accum(self):
        self.assertEqual(effective_batch_size(8, 4, 2), 64)
        self.assertAlmostEqual(sum(scaled_accum_losses([2.0, 4.0], 2)), 3.0)

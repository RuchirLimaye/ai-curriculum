import unittest
from code.fundamentals import num_patch_tokens
from code.implementation import col_pali_maxsim
class TestVLM(unittest.TestCase):
    def test_patches_and_maxsim(self):
        self.assertEqual(num_patch_tokens(336, 336, 14), 576)
        self.assertAlmostEqual(col_pali_maxsim([[1.0, 0.0]], [[0.0, 1.0], [0.8, 0.0]]), 0.8)

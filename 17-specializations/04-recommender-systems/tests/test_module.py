import unittest
from code.implementation import top_k_recommend
class TestRecSys(unittest.TestCase):
    def test_top_k(self):
        self.assertEqual(top_k_recommend([0.8, 0.6], [[0.0, 1.0], [1.0, 0.0], [0.8, 0.6]], 2), [2, 1])

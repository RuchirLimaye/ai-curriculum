import unittest
from code.implementation import detect_skew
class TestDistData(unittest.TestCase):
    def test_skew_detection(self):
        skewed, counts = detect_skew(["hot"]*20 + ["a", "b", "c", "d"], 4, threshold=2.0)
        self.assertTrue(skewed)
        self.assertEqual(sum(counts), 24)

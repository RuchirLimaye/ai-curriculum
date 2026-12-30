import unittest
from code.fundamentals import ctc_greedy_decode
from code.implementation import word_error_rate
class TestASR(unittest.TestCase):
    def test_ctc_and_wer(self):
        self.assertEqual(ctc_greedy_decode(["b", "b", "<blk>", "b"]), ["b", "b"])
        self.assertAlmostEqual(word_error_rate(["the", "cat", "sat"], ["the", "cat", "sat"]), 0.0)
        self.assertAlmostEqual(word_error_rate(["the", "cat", "sat"], ["a", "cat"]), 2/3, places=5)

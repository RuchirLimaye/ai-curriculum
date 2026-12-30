import unittest
from code.fundamentals import perplexity
from code.implementation import learn_bpe_merges, top_p_filter
class TestLLMFund(unittest.TestCase):
    def test_ppl_and_bpe_and_top_p(self):
        self.assertAlmostEqual(perplexity([0.5, 0.25]), 2.828427, places=4)
        merges = learn_bpe_merges(["low", "lower", "lowest"], 2)
        self.assertEqual(merges[0], ("l", "o"))
        filtered = top_p_filter([0.7, 0.2, 0.1], p=0.85)
        self.assertEqual(filtered[2], 0.0)
        self.assertAlmostEqual(sum(filtered), 1.0)

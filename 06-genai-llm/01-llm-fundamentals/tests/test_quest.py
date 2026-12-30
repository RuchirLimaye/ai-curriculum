"""Unit tests for 06-genai-llm/01-llm-fundamentals."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import causal_attention, perplexity_from_probs, top_p_filter, train_bpe_merges


class TestLLMFundamentalsQuest(unittest.TestCase):
    def test_bpe_learns_most_frequent_pair(self):
        merges = train_bpe_merges(["low", "low", "lower", "newest"], num_merges=2)
        self.assertEqual(merges[0], ("l", "o"))
        self.assertEqual(merges[1], ("lo", "w"))

    def test_causal_attention_blocks_future_tokens(self):
        rng = np.random.default_rng(0)
        q = rng.normal(size=(4, 8))
        k = rng.normal(size=(4, 8))
        v = rng.normal(size=(4, 8))
        out, weights = causal_attention(q, k, v)
        self.assertEqual(out.shape, (4, 8))
        # Upper triangle must be ~0
        upper = np.triu(weights, k=1)
        self.assertTrue(np.allclose(upper, 0.0, atol=1e-6))

    def test_perplexity_uniform_distribution(self):
        # Uniform over V=10 tokens -> PPL = 10
        ppl = perplexity_from_probs(np.full(5, 0.1))
        self.assertAlmostEqual(ppl, 10.0, places=5)

    def test_top_p_filter_keeps_nucleus(self):
        logits = np.array([4.0, 2.0, 0.0, -5.0])
        probs = top_p_filter(logits, temperature=1.0, top_p=0.9)
        self.assertAlmostEqual(float(np.sum(probs)), 1.0, places=6)
        self.assertEqual(probs[3], 0.0)


if __name__ == "__main__":
    unittest.main()

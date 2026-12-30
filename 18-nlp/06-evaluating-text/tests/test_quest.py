"""Quest 06 tests: clipped BLEU, brevity penalty, ROUGE-1, and perplexity."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import clipped_ngram_precision, bleu_score, rouge1_f1, perplexity
from src.real_tool import evaluate_candidates


class TestEvaluatingTextQuest(unittest.TestCase):
    def test_clipping_blocks_repetition_attack(self):
        p1 = clipped_ngram_precision(["the", "the", "the"], ["the", "cat", "sat"], n=1)
        self.assertAlmostEqual(p1, 1.0 / 3.0, places=5)

    def test_brevity_penalty_penalizes_short_candidate(self):
        full = bleu_score("the cat sat on the mat", "the cat sat on the mat", max_n=2)
        short = bleu_score("the cat", "the cat sat on the mat", max_n=2)
        self.assertAlmostEqual(full, 1.0, places=5)
        self.assertLess(short, 0.3)

    def test_rouge1_and_perplexity(self):
        _, rec, f1 = rouge1_f1("the cat", "the cat sat on")
        self.assertAlmostEqual(rec, 0.5, places=5)
        self.assertGreater(f1, 0.6)
        self.assertAlmostEqual(perplexity([0.25, 0.25, 0.25, 0.25]), 4.0, places=5)
        self.assertEqual(perplexity([0.5, 0.0]), float("inf"))

    def test_candidate_ranking(self):
        res = evaluate_candidates()
        self.assertGreater(res["Good Paraphrase"][0], res["Repetition Attack"][0])


if __name__ == "__main__":
    unittest.main()

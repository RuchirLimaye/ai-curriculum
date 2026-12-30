"""Unit tests for 06-genai-llm/06-llm-evaluation."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import bleu_1, cohens_kappa, debiased_pairwise_judge, rouge_1_f1, rouge_l_f1


class TestLLMEvalQuest(unittest.TestCase):
    def test_rouge_scores(self):
        self.assertAlmostEqual(rouge_1_f1("the cat sat", "the cat sat"), 1.0)
        self.assertAlmostEqual(rouge_l_f1("the cat sat on mat", "the cat on mat"), 2 * (4 / 5) * (4 / 4) / (4 / 5 + 1.0))
        self.assertEqual(rouge_1_f1("foo", "bar"), 0.0)

    def test_bleu_1_clipping_and_brevity(self):
        # Repeating "the" should be clipped to 1 match out of 4
        score = bleu_1("the the the the", "the cat sat down")
        self.assertAlmostEqual(score, 0.25, places=6)
        # Shorter output gets brevity penalty
        short_score = bleu_1("the", "the cat sat down")
        self.assertLess(short_score, 0.1)

    def test_cohens_kappa(self):
        self.assertAlmostEqual(cohens_kappa([1, 0, 1, 0], [1, 0, 1, 0]), 1.0)
        # Chance agreement on balanced binary labels
        self.assertAlmostEqual(cohens_kappa([1, 1, 0, 0], [1, 0, 1, 0]), 0.0)

    def test_debiased_pairwise_judge(self):
        self.assertEqual(debiased_pairwise_judge("first", "second"), "A")
        self.assertEqual(debiased_pairwise_judge("second", "first"), "B")
        # Position bias: judge always picks 'first' regardless of order -> tie
        self.assertEqual(debiased_pairwise_judge("first", "first"), "tie")


if __name__ == "__main__":
    unittest.main()

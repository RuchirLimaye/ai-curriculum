"""Boss Fight verification for Text Evaluation."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import evaluate_generation


class TestBossFightEval(unittest.TestCase):
    def test_eval_suite(self):
        try:
            out = evaluate_generation("the the the", "the cat sat", [0.5, 0.5, 0.5])
        except NotImplementedError:
            self.skipTest("Boss fight eval starter not implemented yet")
        self.assertAlmostEqual(out["bleu1"], 1.0 / 3.0, places=4)
        self.assertAlmostEqual(out["rouge1_f1"], 1.0 / 3.0, places=4)
        self.assertAlmostEqual(out["perplexity"], 2.0, places=4)


if __name__ == "__main__":
    unittest.main()

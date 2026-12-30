"""Quest 02 tests: PPMI+SVD, Skip-gram NS, cosine similarity, and PyTorch Skip-gram."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import build_cooccurrence_embeddings, train_skipgram_ns, cosine_similarity, solve_analogy
from src.real_tool import TOY_CORPUS, train_torch_skipgram


class TestWordEmbeddingsQuest(unittest.TestCase):
    def test_ppmi_clusters_related_words(self):
        embs, _ = build_cooccurrence_embeddings(TOY_CORPUS, window=2, dim=6)
        sim_pets = cosine_similarity(embs["cat"], embs["dog"])
        sim_unrelated = cosine_similarity(embs["cat"], embs["crown"])
        self.assertGreater(sim_pets, sim_unrelated)

    def test_skipgram_ns_runs_and_clusters(self):
        embs = train_skipgram_ns(TOY_CORPUS, dim=12, epochs=40)
        self.assertIn("king", embs)
        self.assertGreater(cosine_similarity(embs["king"], embs["queen"]), 0.2)

    def test_torch_skipgram_loss_decreases(self):
        embs, losses = train_torch_skipgram(TOY_CORPUS, epochs=30)
        self.assertLess(losses[-1], losses[0])
        self.assertEqual(len(embs["king"]), 16)

    def test_analogy_helper_excludes_inputs(self):
        import numpy as np
        embs = {
            "man": np.array([1.0, 0.0]),
            "woman": np.array([0.0, 1.0]),
            "king": np.array([1.0, 1.0]),
            "queen": np.array([0.0, 2.0]),
        }
        self.assertEqual(solve_analogy("man", "woman", "king", embs), "queen")


if __name__ == "__main__":
    unittest.main()

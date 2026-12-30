"""Quest 03 tests: contextual disambiguation and Arcade A9 notes search."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import encode_sentence_contextual, search_notes, cosine_sim
from src.real_tool import NOTES_DB, QUERIES, build_vocab_and_encoder, encode_torch_text


class TestContextualEmbeddingsQuest(unittest.TestCase):
    def setUp(self):
        self.embs = {
            "bank": np.array([1.0, 0.0, 0.0, 0.0]),
            "river": np.array([0.0, 1.0, 0.0, 0.0]),
            "water": np.array([0.0, 1.0, 0.0, 0.0]),
            "money": np.array([0.0, 0.0, 1.0, 0.0]),
            "deposit": np.array([0.0, 0.0, 1.0, 0.0]),
            "neural": np.array([0.0, 0.0, 0.0, 1.0]),
            "network": np.array([0.0, 0.0, 0.0, 1.0]),
        }
        self.I = np.eye(4)

    def test_polysemous_word_changes_vector_by_context(self):
        _, H_river = encode_sentence_contextual(["river", "bank"], self.embs, self.I, self.I, self.I)
        _, H_money = encode_sentence_contextual(["money", "bank"], self.embs, self.I, self.I, self.I)
        sim = cosine_sim(H_river[1], H_money[1])
        self.assertLess(sim, 0.99)

    def test_search_notes_ranks_matching_topic_first(self):
        notes = [
            "river bank water",
            "money bank deposit",
            "neural network",
        ]
        results = search_notes("deposit money", notes, self.embs, self.I, self.I, self.I, top_k=2)
        self.assertEqual(results[0][0], 1)

    def test_torch_encoder_produces_unit_vectors(self):
        w2i, emb, mha = build_vocab_and_encoder(NOTES_DB, QUERIES)
        v = encode_torch_text(QUERIES[0], w2i, emb, mha)
        self.assertAlmostEqual(float(np.linalg.norm(v)), 1.0, places=5)


if __name__ == "__main__":
    unittest.main()

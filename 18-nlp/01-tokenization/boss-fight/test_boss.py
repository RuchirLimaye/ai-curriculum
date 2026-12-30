"""Boss Fight verification for Tokenization."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import build_and_encode


class TestBossFightTokenization(unittest.TestCase):
    def test_subword_roundtrip_and_compression(self):
        corpus = [
            "playing played player play",
            "learning learned learner learn",
            "tokenization tokens tokenizing",
        ] * 5
        query = "player learning tokens"
        try:
            tokens, decoded = build_and_encode(corpus, query, num_merges=40)
        except NotImplementedError:
            self.skipTest("Boss fight tokenization starter not implemented yet")
        self.assertEqual(decoded, query)
        self.assertLessEqual(len(tokens) / len(query.split()), 2.5)


if __name__ == "__main__":
    unittest.main()

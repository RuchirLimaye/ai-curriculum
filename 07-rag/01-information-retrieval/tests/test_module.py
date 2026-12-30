import unittest
from code.implementation import BM25Index

class TestIR(unittest.TestCase):
    def test_bm25_ranks_and_edge_cases(self):
        idx = BM25Index([["cat", "sat"], ["rag", "bm25", "retrieval"], ["rag", "bm25", "retrieval"]])
        scores = idx.score(["bm25", "retrieval"])
        self.assertEqual(scores[1], scores[2])
        self.assertGreater(scores[1], scores[0])
        self.assertEqual(BM25Index([]).score(["a"]), [])
        self.assertEqual(BM25Index([[]]).score(["a"]), [0.0])

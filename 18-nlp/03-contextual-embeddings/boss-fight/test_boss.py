"""Boss Fight verification for Arcade A9 Notes Search."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import rank_notes


class TestBossFightNotesSearch(unittest.TestCase):
    def test_rank_notes(self):
        notes = ["dogs and cats", "gradient descent", "river bank"]
        note_vecs = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]])
        q_vec = np.array([0.0, 2.0])
        try:
            res = rank_notes(q_vec, note_vecs, notes, top_k=2)
        except NotImplementedError:
            self.skipTest("Boss fight notes search starter not implemented yet")
        self.assertEqual(res[0][0], 1)
        self.assertAlmostEqual(res[0][1], 1.0, places=5)
        self.assertEqual(len(res), 2)


if __name__ == "__main__":
    unittest.main()

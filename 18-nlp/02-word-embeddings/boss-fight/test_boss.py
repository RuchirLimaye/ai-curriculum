"""Boss Fight verification for Word Embeddings."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import find_nearest_analogy


class TestBossFightEmbeddings(unittest.TestCase):
    def test_analogy_solver(self):
        embs = {
            "paris": np.array([1.0, 2.0]),
            "france": np.array([1.0, 0.0]),
            "tokyo": np.array([3.0, 2.0]),
            "japan": np.array([3.0, 0.0]),
            "apple": np.array([-2.0, -2.0]),
        }
        try:
            ans = find_nearest_analogy("paris", "france", "tokyo", embs)
        except NotImplementedError:
            self.skipTest("Boss fight embeddings starter not implemented yet")
        self.assertEqual(ans, "japan")


if __name__ == "__main__":
    unittest.main()

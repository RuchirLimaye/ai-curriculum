"""Quest 05 tests: K-Means inertia monotonicity and sklearn agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from sklearn.metrics import adjusted_rand_score

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import kmeans_scratch


class TestClusteringQuest(unittest.TestCase):
    def test_kmeans_inertia_decreases_and_matches_sklearn(self):
        X, y = make_blobs(n_samples=150, centers=3, cluster_std=0.5, random_state=7)
        centroids, labels, hist = kmeans_scratch(X, k=3, max_iter=50, seed=7)
        self.assertTrue(all(hist[i + 1] <= hist[i] + 1e-9 for i in range(len(hist) - 1)))
        self.assertGreater(adjusted_rand_score(y, labels), 0.95)

        sk = KMeans(n_clusters=3, n_init=10, random_state=7).fit(X)
        self.assertAlmostEqual(hist[-1], sk.inertia_, delta=5.0)


if __name__ == "__main__":
    unittest.main()

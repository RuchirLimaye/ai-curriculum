"""Quest 06 tests: scratch PCA orthogonality and sklearn agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.decomposition import PCA

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import pca_scratch


class TestDRQuest(unittest.TestCase):
    def test_pca_matches_sklearn(self):
        rng = np.random.default_rng(42)
        X = rng.normal(size=(80, 5))
        X[:, 1] = 2.0 * X[:, 0] + rng.normal(0, 0.2, size=80)

        X_proj, comps, ratio = pca_scratch(X, n_components=3)
        sk = PCA(n_components=3).fit(X)
        X_sk = sk.transform(X)

        self.assertTrue(np.allclose(comps @ comps.T, np.eye(3), atol=1e-6))
        self.assertTrue(np.allclose(ratio, sk.explained_variance_ratio_, atol=1e-6))
        # Signs of eigenvectors can flip; compare absolute values.
        self.assertTrue(np.allclose(np.abs(X_proj), np.abs(X_sk), atol=1e-6))


if __name__ == "__main__":
    unittest.main()

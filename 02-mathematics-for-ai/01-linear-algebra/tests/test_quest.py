"""Quest 01 tests: eigen/orthogonality properties and scratch == sklearn PCA agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import cosine_similarity, power_iteration, pca_scratch
from src.real_tool import run_sklearn_pca


class TestLinearAlgebraQuest(unittest.TestCase):
    def test_power_iteration_satisfies_eigen_equation(self):
        A = np.array([[4.0, 1.0], [1.0, 3.0]])
        lam, v = power_iteration(A, num_iters=80)
        self.assertAlmostEqual(np.linalg.norm(v), 1.0, places=6)
        self.assertTrue(np.allclose(A @ v, lam * v, atol=1e-5))

    def test_cosine_similarity_bounds_and_orthogonality(self):
        u = np.array([1.0, 0.0, 0.0])
        v = np.array([0.0, 1.0, 0.0])
        self.assertAlmostEqual(cosine_similarity(u, v), 0.0, places=7)
        self.assertAlmostEqual(cosine_similarity(u, 3.0 * u), 1.0, places=7)
        self.assertAlmostEqual(cosine_similarity(u, -2.0 * u), -1.0, places=7)

    def test_scratch_pca_matches_sklearn(self):
        rng = np.random.default_rng(7)
        X = rng.normal(size=(80, 4)) @ np.array(
            [[2.0, 0.5, 0.0, 0.0], [0.5, 1.0, 0.2, 0.0], [0.0, 0.2, 0.5, 0.1], [0.0, 0.0, 0.1, 0.2]]
        )
        proj_s, comp_s, var_s = pca_scratch(X, k=2)
        proj_sk, comp_sk, var_sk = run_sklearn_pca(X, k=2)
        self.assertTrue(np.allclose(var_s, var_sk, atol=1e-6))
        # Eigenvectors are unique up to sign flip; compare absolute values
        self.assertTrue(np.allclose(np.abs(comp_s), np.abs(comp_sk), atol=1e-5))
        self.assertTrue(np.allclose(np.abs(proj_s), np.abs(proj_sk), atol=1e-5))


if __name__ == "__main__":
    unittest.main()

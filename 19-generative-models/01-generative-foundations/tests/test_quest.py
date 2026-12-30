"""Quest 01 tests: 2D GMM EM, log-likelihood, ancestral sampling, and sklearn agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import fit_gmm_em, gmm_log_likelihood, sample_gmm
from src.real_tool import make_three_blobs, fit_sklearn_gmm


class TestGenerativeFoundationsQuest(unittest.TestCase):
    def test_em_improves_likelihood_and_samples(self):
        X = make_three_blobs(300, seed=42)
        w, m, v = fit_gmm_em(X, k=3, steps=35)
        ll = gmm_log_likelihood(X, w, m, v)
        self.assertGreater(ll, -1000.0)
        samples = sample_gmm(w, m, v, n=150)
        self.assertEqual(samples.shape, (150, 2))
        self.assertLess(float(np.linalg.norm(samples.mean(axis=0) - X.mean(axis=0))), 0.6)

    def test_sklearn_gmm_matches_scratch_means_close(self):
        X = make_three_blobs(300, seed=42)
        _, m_scratch, _ = fit_gmm_em(X, k=3, steps=40)
        gm, _ = fit_sklearn_gmm(X, k=3)
        # Sort by x-coordinate to compare cluster centers
        s_sorted = m_scratch[np.argsort(m_scratch[:, 0])]
        g_sorted = gm.means_[np.argsort(gm.means_[:, 0])]
        self.assertTrue(np.allclose(s_sorted, g_sorted, atol=0.35))


if __name__ == "__main__":
    unittest.main()

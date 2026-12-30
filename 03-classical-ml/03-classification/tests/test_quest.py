"""Quest 03 tests: scratch classifiers vs scikit-learn."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    GaussianNaiveBayesScratch,
    fit_linear_svm_hinge,
    fit_logistic_gd,
    knn_predict,
    predict_logistic_proba,
)


class TestClassificationQuest(unittest.TestCase):
    def test_logistic_matches_sklearn(self):
        X, y = make_classification(
            n_samples=120, n_features=4, n_informative=3, n_redundant=0, random_state=42
        )
        X_s = StandardScaler().fit_transform(X)
        w, b = fit_logistic_gd(X_s, y, lr=0.2, steps=2000, lam=0.01)
        probs = predict_logistic_proba(X_s, w, b)
        sk = LogisticRegression(C=1.0 / (len(X_s) * 0.01), max_iter=1000).fit(X_s, y)
        self.assertTrue(np.allclose(probs, sk.predict_proba(X_s)[:, 1], atol=1e-2))

    def test_knn_matches_sklearn(self):
        rng = np.random.default_rng(1)
        X_tr = rng.normal(size=(40, 3))
        y_tr = (X_tr[:, 0] > 0).astype(int)
        X_te = rng.normal(size=(15, 3))
        preds_s = knn_predict(X_tr, y_tr, X_te, k=3)
        preds_sk = KNeighborsClassifier(n_neighbors=3).fit(X_tr, y_tr).predict(X_te)
        self.assertTrue(np.array_equal(preds_s, preds_sk))

    def test_gaussian_nb_matches_sklearn(self):
        rng = np.random.default_rng(5)
        X = np.vstack([rng.normal(-1.5, 0.7, (40, 3)), rng.normal(1.5, 0.7, (40, 3))])
        y = np.array([0] * 40 + [1] * 40)
        gnb = GaussianNaiveBayesScratch().fit(X, y)
        sk = GaussianNB().fit(X, y)
        self.assertTrue(np.array_equal(gnb.predict(X), sk.predict(X)))

    def test_linear_svm_separates_blobs(self):
        rng = np.random.default_rng(9)
        X = np.vstack([rng.normal(-2.0, 0.4, (30, 2)), rng.normal(2.0, 0.4, (30, 2))])
        y_pm1 = np.array([-1] * 30 + [1] * 30)
        w, b = fit_linear_svm_hinge(X, y_pm1, C=2.0, lr=0.02, steps=1000)
        preds = np.where(X @ w + b >= 0, 1, -1)
        self.assertGreaterEqual(np.mean(preds == y_pm1), 0.98)


if __name__ == "__main__":
    unittest.main()

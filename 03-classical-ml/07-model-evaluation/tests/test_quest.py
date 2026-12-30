"""Quest 07 tests: precision/recall/F1 and ROC-AUC vs sklearn."""
import sys
from pathlib import Path
import unittest
import numpy as np
from sklearn.metrics import precision_recall_fscore_support, roc_auc_score

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import auc_trapezoid, precision_recall_f1, roc_curve_scratch


class TestEvaluationQuest(unittest.TestCase):
    def test_prf1_matches_sklearn(self):
        y_true = np.array([0, 1, 1, 0, 1, 0, 0, 1])
        y_pred = np.array([0, 1, 0, 1, 1, 0, 0, 1])
        p, r, f1 = precision_recall_f1(y_true, y_pred)
        sk_p, sk_r, sk_f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary")
        self.assertAlmostEqual(p, float(sk_p), places=6)
        self.assertAlmostEqual(r, float(sk_r), places=6)
        self.assertAlmostEqual(f1, float(sk_f1), places=6)

    def test_roc_auc_matches_sklearn(self):
        rng = np.random.default_rng(42)
        y_true = rng.integers(0, 2, size=80)
        y_scores = y_true * 0.6 + rng.uniform(0, 0.5, size=80)
        fpr, tpr = roc_curve_scratch(y_true, y_scores)
        auc_s = auc_trapezoid(fpr, tpr)
        self.assertAlmostEqual(auc_s, float(roc_auc_score(y_true, y_scores)), places=4)


if __name__ == "__main__":
    unittest.main()

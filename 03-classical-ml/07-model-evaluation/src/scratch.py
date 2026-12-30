"""Track A: Confusion matrix, Precision/Recall/F1, ROC curve, and AUC from scratch."""
import numpy as np


def confusion_matrix_binary(y_true: np.ndarray, y_pred: np.ndarray):
    """Return (tn, fp, fn, tp)."""
    y_true = np.asarray(y_true, dtype=int)
    y_pred = np.asarray(y_pred, dtype=int)
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    return tn, fp, fn, tp


def precision_recall_f1(y_true: np.ndarray, y_pred: np.ndarray):
    """Return (precision, recall, f1)."""
    _, fp, fn, tp = confusion_matrix_binary(y_true, y_pred)
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        2.0 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )
    return float(precision), float(recall), float(f1)


def roc_curve_scratch(y_true: np.ndarray, y_scores: np.ndarray):
    """Compute (fpr, tpr) across all unique score thresholds."""
    y_true = np.asarray(y_true, dtype=int)
    y_scores = np.asarray(y_scores, dtype=float)
    order = np.argsort(-y_scores, kind="mergesort")
    y_sorted = y_true[order]
    n_pos = max(1, int(np.sum(y_true == 1)))
    n_neg = max(1, int(np.sum(y_true == 0)))
    tps = np.cumsum(y_sorted == 1)
    fps = np.cumsum(y_sorted == 0)
    tpr = np.concatenate([[0.0], tps / n_pos])
    fpr = np.concatenate([[0.0], fps / n_neg])
    return fpr, tpr


def auc_trapezoid(x: np.ndarray, y: np.ndarray) -> float:
    """Trapezoidal area under curve."""
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * (x[1:] - x[:-1])))

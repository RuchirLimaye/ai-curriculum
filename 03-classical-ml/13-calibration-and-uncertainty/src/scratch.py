"""Track A: Brier Score, Reliability Curve, and Expected Calibration Error (ECE) from scratch."""
import numpy as np


def brier_score_scratch(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    """Mean squared error between binary labels and predicted probabilities."""
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    return float(np.mean((y_prob - y_true) ** 2))


def reliability_curve_scratch(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10):
    """Return (prob_true, prob_pred, bin_counts) for non-empty uniform bins in [0, 1]."""
    y_true = np.asarray(y_true, dtype=float)
    y_prob = np.asarray(y_prob, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    prob_true, prob_pred, counts = [], [], []
    for i in range(n_bins):
        if i == n_bins - 1:
            mask = (y_prob >= edges[i]) & (y_prob <= edges[i + 1])
        else:
            mask = (y_prob >= edges[i]) & (y_prob < edges[i + 1])
        if np.any(mask):
            prob_true.append(float(np.mean(y_true[mask])))
            prob_pred.append(float(np.mean(y_prob[mask])))
            counts.append(int(np.sum(mask)))
    return np.asarray(prob_true), np.asarray(prob_pred), np.asarray(counts)


def expected_calibration_error(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    """Weighted average |accuracy - confidence| across calibration bins."""
    prob_true, prob_pred, counts = reliability_curve_scratch(y_true, y_prob, n_bins=n_bins)
    total = int(np.sum(counts))
    if total == 0:
        return 0.0
    return float(np.sum((counts / total) * np.abs(prob_true - prob_pred)))

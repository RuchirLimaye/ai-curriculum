"""Expected Calibration Error (ECE) and temperature-scaled softmax."""
from __future__ import annotations
import math

def expected_calibration_error(y_true: list[int], y_prob: list[float], n_bins: int = 10) -> float:
    if len(y_true) != len(y_prob) or not y_true or n_bins <= 0:
        raise ValueError("Invalid calibration inputs")
    n = len(y_true)
    ece = 0.0
    for b in range(n_bins):
        lo, hi = b / n_bins, (b + 1) / n_bins
        idxs = [i for i, p in enumerate(y_prob) if (lo <= p < hi) or (b == n_bins - 1 and p == 1.0)]
        if not idxs:
            continue
        acc = sum(y_true[i] for i in idxs) / len(idxs)
        conf = sum(y_prob[i] for i in idxs) / len(idxs)
        ece += (len(idxs) / n) * abs(acc - conf)
    return ece

"""From-scratch Responsible AI primitives: Demographic Parity, Equalized Odds, and FGSM."""
from __future__ import annotations

from typing import Optional, Sequence
import numpy as np


def demographic_parity_diff(
    y_pred: Sequence[int], sensitive_attr: Sequence[object]
) -> float:
    """Compute Demographic Parity Difference: max_a P(y_hat=1|A=a) - min_a P(y_hat=1|A=a)."""
    preds = np.asarray(y_pred, dtype=int)
    groups = np.asarray(sensitive_attr)
    if preds.size == 0 or preds.size != groups.size:
        raise ValueError("y_pred and sensitive_attr must be non-empty and equal length")

    unique_groups = np.unique(groups)
    if unique_groups.size < 2:
        return 0.0

    rates = [float(np.mean(preds[groups == g] == 1)) for g in unique_groups]
    return float(max(rates) - min(rates))


def equalized_odds_diff(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    sensitive_attr: Sequence[object],
) -> float:
    """Compute Equalized Odds Difference: max(TPR gap, FPR gap) across sensitive groups."""
    truth = np.asarray(y_true, dtype=int)
    preds = np.asarray(y_pred, dtype=int)
    groups = np.asarray(sensitive_attr)
    if truth.size == 0 or truth.size != preds.size or truth.size != groups.size:
        raise ValueError("y_true, y_pred, and sensitive_attr must be non-empty and equal length")

    unique_groups = np.unique(groups)
    if unique_groups.size < 2:
        return 0.0

    tprs = []
    fprs = []
    for g in unique_groups:
        mask = groups == g
        pos_mask = mask & (truth == 1)
        neg_mask = mask & (truth == 0)
        if np.any(pos_mask):
            tprs.append(float(np.mean(preds[pos_mask] == 1)))
        if np.any(neg_mask):
            fprs.append(float(np.mean(preds[neg_mask] == 1)))

    tpr_gap = (max(tprs) - min(tprs)) if len(tprs) >= 2 else 0.0
    fpr_gap = (max(fprs) - min(fprs)) if len(fprs) >= 2 else 0.0
    return float(max(tpr_gap, fpr_gap))


def adversarial_sign_step(
    x: Sequence[float],
    grad_x: Sequence[float],
    eps: float,
    clip_min: Optional[float] = None,
    clip_max: Optional[float] = None,
) -> np.ndarray:
    """Apply a single FGSM perturbation: x_adv = x + eps * sign(grad_x), optionally clipped."""
    if eps < 0:
        raise ValueError("eps must be non-negative")
    x_arr = np.asarray(x, dtype=float)
    grad_arr = np.asarray(grad_x, dtype=float)
    if x_arr.shape != grad_arr.shape:
        raise ValueError("x and grad_x must have the same shape")

    x_adv = x_arr + eps * np.sign(grad_arr)
    if clip_min is not None or clip_max is not None:
        x_adv = np.clip(x_adv, clip_min, clip_max)
    return x_adv

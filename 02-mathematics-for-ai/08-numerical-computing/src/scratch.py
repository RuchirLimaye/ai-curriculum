"""Track A: Log-sum-exp, stable softmax, condition number, and Kahan summation."""
import numpy as np


def log_sum_exp(x: np.ndarray) -> float:
    """Numerically stable log(sum(exp(x))) via max-shift trick."""
    arr = np.asarray(x, dtype=float)
    m = float(np.max(arr))
    return float(m + np.log(np.sum(np.exp(arr - m))))


def stable_softmax(x: np.ndarray) -> np.ndarray:
    """Shift-invariant, overflow-safe softmax(x)."""
    arr = np.asarray(x, dtype=float)
    shifted = arr - np.max(arr)
    exp_x = np.exp(shifted)
    return exp_x / np.sum(exp_x)


def condition_number(A: np.ndarray) -> float:
    """2-norm condition number kappa(A) = sigma_max / sigma_min."""
    s = np.linalg.svd(np.asarray(A, dtype=float), compute_uv=False)
    if s[-1] == 0.0:
        return float("inf")
    return float(s[0] / s[-1])


def kahan_sum(xs: np.ndarray) -> float:
    """Compensated summation reducing O(n * eps) rounding error to O(eps)."""
    total = 0.0
    c = 0.0
    for x in xs:
        y = float(x) - c
        t = total + y
        c = (t - total) - y
        total = t
    return total

"""Boss Fight starter: precision rescue for log-softmax and ill-conditioned systems."""
import numpy as np


def stable_log_softmax(logits: np.ndarray) -> np.ndarray:
    """Return log(softmax(logits)) without overflow or log(0) underflow."""
    raise NotImplementedError("Use max-shift and subtract log-sum-exp directly!")


def solve_regularized(A: np.ndarray, b: np.ndarray, reg: float = 1e-4) -> np.ndarray:
    """Solve (A^T A + reg * I) x = A^T b for ill-conditioned A."""
    raise NotImplementedError("Solve the Tikhonov-regularized normal equations!")

"""Track A: Entropy, Cross-Entropy, KL Divergence, and Softmax+CE gradient."""
import numpy as np


def entropy(p: np.ndarray, eps: float = 1e-12) -> float:
    """Shannon entropy H(P) = -sum p * log(p) in nats."""
    p_arr = np.asarray(p, dtype=float)
    mask = p_arr > 0.0
    return float(-np.sum(p_arr[mask] * np.log(p_arr[mask] + eps)))


def cross_entropy(p: np.ndarray, q: np.ndarray, eps: float = 1e-12) -> float:
    """Cross-entropy H(P, Q) = -sum p * log(q) in nats."""
    p_arr = np.asarray(p, dtype=float)
    q_arr = np.clip(np.asarray(q, dtype=float), eps, 1.0)
    return float(-np.sum(p_arr * np.log(q_arr)))


def kl_divergence(p: np.ndarray, q: np.ndarray, eps: float = 1e-12) -> float:
    """KL divergence D_KL(P || Q) = sum p * log(p / q) in nats."""
    p_arr = np.asarray(p, dtype=float)
    q_arr = np.clip(np.asarray(q, dtype=float), eps, 1.0)
    mask = p_arr > 0.0
    return float(np.sum(p_arr[mask] * np.log(p_arr[mask] / q_arr[mask])))


def softmax_cross_entropy_and_grad(
    logits: np.ndarray, y_onehot: np.ndarray
) -> tuple[float, np.ndarray]:
    """Numerically stable softmax cross-entropy loss and dL/d(logits) = probs - y_onehot."""
    shifted = logits - np.max(logits)
    exp_l = np.exp(shifted)
    probs = exp_l / np.sum(exp_l)
    log_probs = shifted - np.log(np.sum(exp_l))
    loss = float(-np.sum(y_onehot * log_probs))
    grad = probs - y_onehot
    return loss, grad

"""Track A: Manual INT8/INT-b symmetric quantization, SNR, and magnitude pruning."""
import numpy as np


def quantize_symmetric(w: np.ndarray, num_bits: int = 8) -> tuple[np.ndarray, float]:
    """Symmetric uniform quantization to [-q_max, q_max] where q_max = 2^(b-1) - 1."""
    q_max = (1 << (num_bits - 1)) - 1
    max_abs = float(np.max(np.abs(w)))
    scale = max_abs / q_max if max_abs > 0.0 else 1.0
    q = np.clip(np.round(w / scale), -q_max, q_max)
    if num_bits <= 8:
        q = q.astype(np.int8)
    return q, scale


def quantize_int8_symmetric(w: np.ndarray) -> tuple[np.ndarray, float]:
    return quantize_symmetric(w, num_bits=8)


def dequantize_int8_symmetric(q: np.ndarray, scale: float) -> np.ndarray:
    return q.astype(np.float64) * scale


def quantization_snr_db(w: np.ndarray, w_hat: np.ndarray, eps: float = 1e-12) -> float:
    signal_power = float(np.sum(w.astype(np.float64) ** 2))
    noise_power = float(np.sum((w.astype(np.float64) - w_hat.astype(np.float64)) ** 2))
    return float(10.0 * np.log10((signal_power + eps) / (noise_power + eps)))


def magnitude_prune(w: np.ndarray, sparsity: float) -> np.ndarray:
    """Zero out the smallest `sparsity` fraction of weights by absolute value."""
    assert 0.0 <= sparsity < 1.0
    if sparsity == 0.0:
        return w.copy()
    threshold = np.quantile(np.abs(w), sparsity)
    return np.where(np.abs(w) <= threshold, 0.0, w)

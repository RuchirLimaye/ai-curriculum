"""Scaled dot-product attention, multi-head self-attention and positional encodings (forward pass only)."""
from __future__ import annotations

import numpy as np


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x = x - x.max(axis=axis, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=axis, keepdims=True)


def causal_mask(n: int) -> np.ndarray:
    """True where attention is allowed: token i may look at tokens j <= i."""
    return np.tril(np.ones((n, n), dtype=bool))


def scaled_dot_product_attention(Q: np.ndarray, K: np.ndarray, V: np.ndarray, mask: np.ndarray | None = None):
    """softmax(Q K^T / sqrt(d_k)) V.  Q: (..., n_q, d_k)  K: (..., n_k, d_k)  V: (..., n_k, d_v)."""
    d_k = Q.shape[-1]
    scores = Q @ np.swapaxes(K, -1, -2) / np.sqrt(d_k)
    if mask is not None:
        scores = np.where(mask, scores, -1e9)             # blocked positions get ~0 probability
    weights = softmax(scores, axis=-1)
    return weights @ V, weights


def sinusoidal_positional_encoding(n_positions: int, d_model: int) -> np.ndarray:
    pos = np.arange(n_positions)[:, None]
    i = np.arange(d_model)[None, :]
    angle = pos / np.power(10000.0, (2 * (i // 2)) / d_model)
    pe = np.zeros((n_positions, d_model))
    pe[:, 0::2] = np.sin(angle[:, 0::2])
    pe[:, 1::2] = np.cos(angle[:, 1::2])
    return pe


class MultiHeadSelfAttention:
    def __init__(self, d_model: int, n_heads: int, seed: int = 0) -> None:
        if d_model % n_heads:
            raise ValueError("d_model must be divisible by n_heads")
        self.d_model, self.n_heads, self.d_head = d_model, n_heads, d_model // n_heads
        rng = np.random.default_rng(seed)
        scale = np.sqrt(1.0 / d_model)
        self.Wq, self.Wk, self.Wv, self.Wo = (rng.normal(0, scale, (d_model, d_model)) for _ in range(4))

    def _split(self, x: np.ndarray) -> np.ndarray:                 # (n, d_model) -> (heads, n, d_head)
        n = x.shape[0]
        return x.reshape(n, self.n_heads, self.d_head).transpose(1, 0, 2)

    def forward(self, x: np.ndarray, causal: bool = False):
        n = x.shape[0]
        Q, K, V = (self._split(x @ W) for W in (self.Wq, self.Wk, self.Wv))
        mask = causal_mask(n) if causal else None
        heads, weights = scaled_dot_product_attention(Q, K, V, mask)    # (heads, n, d_head), (heads, n, n)
        concat = heads.transpose(1, 0, 2).reshape(n, self.d_model)
        return concat @ self.Wo, weights

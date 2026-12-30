"""Track A: Scaled dot-product attention, causal mask, and multi-head attention in NumPy."""
import numpy as np


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x_max = np.max(x, axis=axis, keepdims=True)
    e = np.exp(x - x_max)
    return e / np.sum(e, axis=axis, keepdims=True)


def causal_mask(seq_len: int) -> np.ndarray:
    """Upper-triangular mask with -inf above the main diagonal."""
    mask = np.triu(np.full((seq_len, seq_len), -np.inf), k=1)
    return mask


def scaled_dot_product_attention(
    Q: np.ndarray,
    K: np.ndarray,
    V: np.ndarray,
    is_causal: bool = False,
):
    """Compute Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k) + M) V.
    Supports shapes (..., T, d_k) for Q, K and (..., T, d_v) for V.
    Returns (output, attention_weights).
    """
    d_k = Q.shape[-1]
    scores = np.matmul(Q, np.swapaxes(K, -2, -1)) / np.sqrt(d_k)
    if is_causal:
        T_q, T_k = Q.shape[-2], K.shape[-2]
        assert T_q == T_k, "Causal mask assumes square self-attention"
        scores = scores + causal_mask(T_q)
    weights = softmax(scores, axis=-1)
    output = np.matmul(weights, V)
    return output, weights


def multi_head_attention_scratch(
    x: np.ndarray,
    W_q: np.ndarray,
    W_k: np.ndarray,
    W_v: np.ndarray,
    W_o: np.ndarray,
    num_heads: int,
    is_causal: bool = False,
) -> np.ndarray:
    """Multi-head self-attention for x: (B, T, D), projection weights (D, D)."""
    B, T, D = x.shape
    assert D % num_heads == 0
    d_k = D // num_heads

    Q = (x @ W_q).reshape(B, T, num_heads, d_k).transpose(0, 2, 1, 3)
    K = (x @ W_k).reshape(B, T, num_heads, d_k).transpose(0, 2, 1, 3)
    V = (x @ W_v).reshape(B, T, num_heads, d_k).transpose(0, 2, 1, 3)

    attn_out, _ = scaled_dot_product_attention(Q, K, V, is_causal=is_causal)
    concat = attn_out.transpose(0, 2, 1, 3).reshape(B, T, D)
    return concat @ W_o

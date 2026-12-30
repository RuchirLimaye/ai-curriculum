"""Track A: Pre-LN causal GPT block and sinusoidal positional encoding in NumPy."""
import numpy as np


def _softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x_max = np.max(x, axis=axis, keepdims=True)
    e = np.exp(x - x_max)
    return e / np.sum(e, axis=axis, keepdims=True)


def layer_norm(x: np.ndarray, gamma: np.ndarray, beta: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    mean = np.mean(x, axis=-1, keepdims=True)
    var = np.var(x, axis=-1, keepdims=True)
    return gamma * (x - mean) / np.sqrt(var + eps) + beta


def gelu_scratch(x: np.ndarray) -> np.ndarray:
    return 0.5 * x * (1.0 + np.tanh(np.sqrt(2.0 / np.pi) * (x + 0.044715 * (x ** 3))))


def sinusoidal_positional_encoding(seq_len: int, d_model: int) -> np.ndarray:
    pos = np.arange(seq_len)[:, None]
    i = np.arange(0, d_model, 2)[None, :]
    angles = pos / np.power(10000.0, i / d_model)
    pe = np.zeros((seq_len, d_model), dtype=np.float64)
    pe[:, 0::2] = np.sin(angles)
    pe[:, 1::2] = np.cos(angles[:, : pe[:, 1::2].shape[1]])
    return pe


def tiny_gpt_block_scratch(x: np.ndarray, params: dict, num_heads: int) -> np.ndarray:
    """Pre-LN causal Transformer block in NumPy.
    x: (B, T, D)
    """
    B, T, D = x.shape
    d_k = D // num_heads

    # 1. Pre-LN + Causal Multi-Head Self-Attention
    h1 = layer_norm(x, params["ln1_g"], params["ln1_b"])
    Q = (h1 @ params["W_q"]).reshape(B, T, num_heads, d_k).transpose(0, 2, 1, 3)
    K = (h1 @ params["W_k"]).reshape(B, T, num_heads, d_k).transpose(0, 2, 1, 3)
    V = (h1 @ params["W_v"]).reshape(B, T, num_heads, d_k).transpose(0, 2, 1, 3)

    scores = np.matmul(Q, np.swapaxes(K, -2, -1)) / np.sqrt(d_k)
    mask = np.triu(np.full((T, T), -np.inf), k=1)
    weights = _softmax(scores + mask, axis=-1)
    attn_out = np.matmul(weights, V).transpose(0, 2, 1, 3).reshape(B, T, D)
    x = x + attn_out @ params["W_o"]

    # 2. Pre-LN + FFN
    h2 = layer_norm(x, params["ln2_g"], params["ln2_b"])
    ffn = gelu_scratch(h2 @ params["W_1"] + params["b_1"]) @ params["W_2"] + params["b_2"]
    return x + ffn

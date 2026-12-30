"""Track A: Vanilla RNN and LSTM forward pass from scratch in NumPy."""
import numpy as np


def _sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, -40.0, 40.0)
    return 1.0 / (1.0 + np.exp(-x))


def rnn_forward_scratch(
    x: np.ndarray,
    W_ih: np.ndarray,
    W_hh: np.ndarray,
    b_ih: np.ndarray,
    b_hh: np.ndarray,
    h0: np.ndarray | None = None,
):
    """Unrolled vanilla RNN.
    x: (B, T, D_in), W_ih: (H, D_in), W_hh: (H, H)
    """
    B, T, _ = x.shape
    H = W_hh.shape[0]
    h = np.zeros((B, H), dtype=x.dtype) if h0 is None else h0.copy()
    outputs = []
    for t in range(T):
        h = np.tanh(x[:, t, :] @ W_ih.T + b_ih + h @ W_hh.T + b_hh)
        outputs.append(h)
    return np.stack(outputs, axis=1), h


def lstm_forward_scratch(
    x: np.ndarray,
    W_ih: np.ndarray,
    W_hh: np.ndarray,
    b_ih: np.ndarray,
    b_hh: np.ndarray,
    h0: np.ndarray | None = None,
    c0: np.ndarray | None = None,
):
    """Unrolled LSTM matching PyTorch gate order (i, f, g, o).
    x: (B, T, D_in), W_ih: (4H, D_in), W_hh: (4H, H)
    """
    B, T, _ = x.shape
    H = W_hh.shape[1]
    h = np.zeros((B, H), dtype=x.dtype) if h0 is None else h0.copy()
    c = np.zeros((B, H), dtype=x.dtype) if c0 is None else c0.copy()
    outputs = []
    for t in range(T):
        gates = x[:, t, :] @ W_ih.T + b_ih + h @ W_hh.T + b_hh
        i = _sigmoid(gates[:, 0:H])
        f = _sigmoid(gates[:, H : 2 * H])
        g = np.tanh(gates[:, 2 * H : 3 * H])
        o = _sigmoid(gates[:, 3 * H : 4 * H])
        c = f * c + i * g
        h = o * np.tanh(c)
        outputs.append(h)
    return np.stack(outputs, axis=1), (h, c)

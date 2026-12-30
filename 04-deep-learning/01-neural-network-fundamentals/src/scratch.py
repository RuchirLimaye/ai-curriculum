"""Track A: 2-layer MLP from scratch in NumPy (ReLU/tanh + BCE)."""
import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    z = np.clip(z, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def mlp_forward_and_loss(X: np.ndarray, y: np.ndarray, W1, b1, W2, b2):
    """Forward pass + binary cross-entropy loss for a 2-layer tanh->sigmoid MLP."""
    z1 = X @ W1 + b1
    h1 = np.tanh(z1)
    z2 = h1 @ W2 + b2
    p = sigmoid(z2)
    eps = 1e-12
    loss = float(-np.mean(y * np.log(p + eps) + (1.0 - y) * np.log(1.0 - p + eps)))
    return loss, (X, h1, p)


def mlp_backward(cache, y: np.ndarray, W2: np.ndarray):
    X, h1, p = cache
    n = len(y)
    dz2 = (p - y) / n
    dW2 = h1.T @ dz2
    db2 = np.sum(dz2, axis=0)
    dh1 = dz2 @ W2.T
    dz1 = dh1 * (1.0 - h1 ** 2)
    dW1 = X.T @ dz1
    db1 = np.sum(dz1, axis=0)
    return dW1, db1, dW2, db2


def train_xor_scratch(seed: int = 42, lr: float = 0.5, steps: int = 800):
    rng = np.random.default_rng(seed)
    X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
    y = np.array([[0], [1], [1], [0]], dtype=float)
    W1 = rng.normal(0, 1.0, size=(2, 4))
    b1 = np.zeros(4)
    W2 = rng.normal(0, 1.0, size=(4, 1))
    b2 = np.zeros(1)
    for _ in range(steps):
        _, cache = mlp_forward_and_loss(X, y, W1, b1, W2, b2)
        dW1, db1, dW2, db2 = mlp_backward(cache, y, W2)
        W1 -= lr * dW1; b1 -= lr * db1
        W2 -= lr * dW2; b2 -= lr * db2
    _, (_, _, p) = mlp_forward_and_loss(X, y, W1, b1, W2, b2)
    return (p > 0.5).astype(int).ravel(), (W1, b1, W2, b2)

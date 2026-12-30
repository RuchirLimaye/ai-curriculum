"""Track A: Derivatives, activations, finite differences, and 1D chain rule."""
import numpy as np


def sigmoid(z: np.ndarray | float) -> np.ndarray | float:
    return 1.0 / (1.0 + np.exp(-z))


def sigmoid_grad(z: np.ndarray | float) -> np.ndarray | float:
    s = sigmoid(z)
    return s * (1.0 - s)


def relu(z: np.ndarray | float) -> np.ndarray | float:
    return np.maximum(0.0, z)


def relu_grad(z: np.ndarray | float) -> np.ndarray | float:
    return np.where(np.asarray(z) > 0.0, 1.0, 0.0)


def central_diff(f, x: float, eps: float = 1e-6) -> float:
    """Central finite-difference derivative (f(x+eps) - f(x-eps)) / (2*eps)."""
    return float((f(x + eps) - f(x - eps)) / (2.0 * eps))


def chain_rule_1d_mlp(
    x: float, w1: float, b1: float, w2: float, b2: float, y_true: float
) -> tuple[float, dict[str, float]]:
    """Forward and backward pass for L = 0.5 * (w2 * sigmoid(w1*x + b1) + b2 - y_true)^2."""
    z1 = w1 * x + b1
    a1 = float(sigmoid(z1))
    y_hat = w2 * a1 + b2
    err = y_hat - y_true
    loss = 0.5 * err * err

    dy_hat = err
    dw2 = dy_hat * a1
    db2 = dy_hat
    da1 = dy_hat * w2
    dz1 = da1 * float(sigmoid_grad(z1))
    dw1 = dz1 * x
    db1 = dz1
    return float(loss), {"dw1": float(dw1), "db1": float(db1), "dw2": float(dw2), "db2": float(db2)}

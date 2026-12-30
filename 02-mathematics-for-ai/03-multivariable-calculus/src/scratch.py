"""Track A: Numerical gradient, Hessian, critical-point classifier, and 2-layer backprop."""
import numpy as np


def numerical_gradient(f, x: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Central finite-difference gradient of scalar function f at x."""
    x = np.asarray(x, dtype=float)
    grad = np.zeros_like(x)
    for i in range(x.size):
        e = np.zeros_like(x)
        e.flat[i] = eps
        grad.flat[i] = (f(x + e) - f(x - e)) / (2.0 * eps)
    return grad


def numerical_hessian(f, x: np.ndarray, eps: float = 1e-4) -> np.ndarray:
    """Central finite-difference Hessian matrix of scalar function f at x."""
    x = np.asarray(x, dtype=float)
    n = x.size
    H = np.zeros((n, n), dtype=float)
    for i in range(n):
        ei = np.zeros_like(x)
        ei.flat[i] = eps
        g_plus = numerical_gradient(f, x + ei, eps=eps)
        g_minus = numerical_gradient(f, x - ei, eps=eps)
        H[i, :] = (g_plus - g_minus) / (2.0 * eps)
    return 0.5 * (H + H.T)


def classify_critical_point(H: np.ndarray, tol: float = 1e-7) -> str:
    """Classify a critical point from Hessian eigenvalues."""
    eigvals = np.linalg.eigvalsh(H)
    if np.all(eigvals > tol):
        return "minimum"
    if np.all(eigvals < -tol):
        return "maximum"
    if np.any(eigvals > tol) and np.any(eigvals < -tol):
        return "saddle"
    return "degenerate"


def two_layer_backprop(
    X: np.ndarray, y: np.ndarray, W1: np.ndarray, b1: np.ndarray, W2: np.ndarray, b2: np.ndarray
) -> tuple[float, dict[str, np.ndarray]]:
    """Forward & backward pass for 2-layer ReLU MLP with MSE loss 0.5 * mean((y_hat - y)^2)."""
    n = X.shape[0]
    Z1 = X @ W1 + b1
    A1 = np.maximum(0.0, Z1)
    y_hat = A1 @ W2 + b2
    diff = y_hat - y
    loss = float(0.5 * np.mean(diff ** 2))

    d_yhat = diff / (n * y.shape[1]) if y.ndim > 1 else diff / n
    dW2 = A1.T @ d_yhat
    db2 = np.sum(d_yhat, axis=0)
    dA1 = d_yhat @ W2.T
    dZ1 = dA1 * (Z1 > 0.0)
    dW1 = X.T @ dZ1
    db1 = np.sum(dZ1, axis=0)
    return loss, {"dW1": dW1, "db1": db1, "dW2": dW2, "db2": db2}

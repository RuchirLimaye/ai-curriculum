"""Track A: Multivariate Ridge regression from scratch."""
import numpy as np


def ridge_loss_and_grad(X: np.ndarray, y: np.ndarray, w: np.ndarray, b: float, lam: float):
    """Return (loss, grad_w, grad_b) for Ridge regression (bias b is unpenalized)."""
    n = len(y)
    err = (X @ w + b) - y
    loss = float(np.mean(err ** 2) + lam * np.sum(w ** 2))
    grad_w = (2.0 / n) * (X.T @ err) + 2.0 * lam * w
    grad_b = float((2.0 / n) * np.sum(err))
    return loss, grad_w, grad_b


def fit_ridge_gd(X: np.ndarray, y: np.ndarray, lam: float = 0.1, lr: float = 0.05, steps: int = 2000):
    w = np.zeros(X.shape[1], dtype=float)
    b = 0.0
    history = []
    for _ in range(steps):
        loss, gw, gb = ridge_loss_and_grad(X, y, w, b, lam)
        w -= lr * gw
        b -= lr * gb
        history.append(loss)
    return w, b, history


def fit_ridge_closed_form(X: np.ndarray, y: np.ndarray, lam: float = 0.1):
    """Closed form with an unpenalized intercept column."""
    n, d = X.shape
    X_aug = np.column_stack([X, np.ones(n)])
    reg = np.eye(d + 1)
    reg[-1, -1] = 0.0
    theta = np.linalg.solve(X_aug.T @ X_aug + n * lam * reg, X_aug.T @ y)
    return theta[:-1], float(theta[-1])

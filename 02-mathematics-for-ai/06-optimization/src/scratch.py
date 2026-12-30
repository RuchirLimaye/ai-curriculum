"""Track A: Gradient Descent, Momentum, and Adam from scratch."""
import numpy as np


def canyon_loss_and_grad(xy: np.ndarray, a: float = 1.0, b: float = 20.0):
    """Elongated 2D quadratic bowl f(x, y) = 0.5 * (a*x^2 + b*y^2)."""
    x, y = float(xy[0]), float(xy[1])
    loss = 0.5 * (a * x * x + b * y * y)
    grad = np.array([a * x, b * y], dtype=float)
    return loss, grad


def run_sgd(x0: np.ndarray, grad_fn, lr: float = 0.08, steps: int = 50) -> np.ndarray:
    x = np.array(x0, dtype=float)
    path = [x.copy()]
    for _ in range(steps):
        x = x - lr * grad_fn(x)
        path.append(x.copy())
    return np.array(path)


def run_momentum(x0: np.ndarray, grad_fn, lr: float = 0.08, beta: float = 0.85, steps: int = 50) -> np.ndarray:
    x = np.array(x0, dtype=float)
    v = np.zeros_like(x)
    path = [x.copy()]
    for _ in range(steps):
        v = beta * v + grad_fn(x)
        x = x - lr * v
        path.append(x.copy())
    return np.array(path)


def run_adam(
    x0: np.ndarray, grad_fn, lr: float = 0.3, beta1: float = 0.9, beta2: float = 0.999, eps: float = 1e-8, steps: int = 50
) -> np.ndarray:
    x = np.array(x0, dtype=float)
    m = np.zeros_like(x)
    v = np.zeros_like(x)
    path = [x.copy()]
    for t in range(1, steps + 1):
        g = grad_fn(x)
        m = beta1 * m + (1.0 - beta1) * g
        v = beta2 * v + (1.0 - beta2) * (g * g)
        m_hat = m / (1.0 - beta1 ** t)
        v_hat = v / (1.0 - beta2 ** t)
        x = x - lr * m_hat / (np.sqrt(v_hat) + eps)
        path.append(x.copy())
    return np.array(path)

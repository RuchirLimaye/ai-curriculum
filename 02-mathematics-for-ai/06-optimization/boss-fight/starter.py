"""Boss Fight starter: minimize the Rosenbrock function from (-1.2, 1.0)."""
import numpy as np


def rosenbrock_grad(xy: np.ndarray) -> np.ndarray:
    x, y = float(xy[0]), float(xy[1])
    dx = -2.0 * (1.0 - x) - 400.0 * x * (y - x * x)
    dy = 200.0 * (y - x * x)
    return np.array([dx, dy], dtype=float)


def minimize_rosenbrock(x0: np.ndarray) -> np.ndarray:
    """Return final (x, y) close to (1.0, 1.0) using your optimizer."""
    raise NotImplementedError("Implement Adam or tuned Momentum here!")

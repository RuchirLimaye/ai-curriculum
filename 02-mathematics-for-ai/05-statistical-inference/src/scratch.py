"""Track A: Sample stats, Welch t-statistic, bootstrap CI, and MAP/Ridge regression."""
import numpy as np


def sample_stats(x: np.ndarray) -> tuple[float, float, float]:
    """Return (mean, unbiased_variance, standard_error) using Bessel's correction (n - 1)."""
    arr = np.asarray(x, dtype=float)
    n = arr.size
    mean = float(np.mean(arr))
    var = float(np.sum((arr - mean) ** 2) / (n - 1))
    se = float(np.sqrt(var / n))
    return mean, var, se


def welch_t_stat(a: np.ndarray, b: np.ndarray) -> float:
    """Two-sample Welch t-statistic comparing means of a and b."""
    ma, va, _ = sample_stats(a)
    mb, vb, _ = sample_stats(b)
    return float((ma - mb) / np.sqrt(va / len(a) + vb / len(b)))


def bootstrap_ci(
    x: np.ndarray, n_boot: int = 1000, alpha: float = 0.05, seed: int = 42
) -> tuple[float, float]:
    """Percentile bootstrap confidence interval for the sample mean."""
    rng = np.random.default_rng(seed)
    arr = np.asarray(x, dtype=float)
    idx = rng.integers(0, arr.size, size=(n_boot, arr.size))
    means = np.mean(arr[idx], axis=1)
    low, high = np.percentile(means, [100 * alpha / 2.0, 100 * (1.0 - alpha / 2.0)])
    return float(low), float(high)


def ridge_map_fit(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    """Closed-form MAP / Ridge linear regression: (X^T X + lam * I)^(-1) X^T y."""
    d = X.shape[1]
    return np.linalg.solve(X.T @ X + lam * np.eye(d), X.T @ y)

"""Track A: ML fundamentals (splitting, polynomial features, OLS, MSE) from scratch."""
import numpy as np


def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Return Mean Squared Error."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    return float(np.mean((y_true - y_pred) ** 2))


def train_test_split_scratch(
    X: np.ndarray, y: np.ndarray, test_size: float = 0.2, seed: int = 42
):
    """Shuffle and split arrays into (X_train, X_test, y_train, y_test)."""
    X = np.asarray(X)
    y = np.asarray(y)
    n = len(X)
    n_test = max(1, int(round(n * test_size)))
    rng = np.random.default_rng(seed)
    idx = rng.permutation(n)
    test_idx, train_idx = idx[:n_test], idx[n_test:]
    return X[train_idx], X[test_idx], y[train_idx], y[test_idx]


def polynomial_features_1d(x: np.ndarray, degree: int) -> np.ndarray:
    """Build Vandermonde-style polynomial design matrix [1, x, x^2, ..., x^degree]."""
    x_1d = np.asarray(x, dtype=float).ravel()
    return np.column_stack([x_1d ** d for d in range(degree + 1)])


def fit_poly_ols(x: np.ndarray, y: np.ndarray, degree: int) -> np.ndarray:
    """Fit 1D polynomial OLS weights via least squares."""
    Phi = polynomial_features_1d(x, degree)
    weights, *_ = np.linalg.lstsq(Phi, np.asarray(y, dtype=float), rcond=None)
    return weights


def predict_poly_ols(x: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """Predict using fitted polynomial weights."""
    degree = len(weights) - 1
    return polynomial_features_1d(x, degree) @ weights

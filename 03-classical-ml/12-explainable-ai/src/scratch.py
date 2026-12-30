"""Track A: Permutation Importance and 1D Partial Dependence from scratch."""
import numpy as np


def permutation_importance_scratch(
    predict_fn, X: np.ndarray, y: np.ndarray, n_repeats: int = 5, seed: int = 42
) -> np.ndarray:
    """Compute MSE increase when permuting each feature column."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    baseline_mse = float(np.mean((y - predict_fn(X)) ** 2))
    rng = np.random.default_rng(seed)
    importances = np.zeros(X.shape[1], dtype=float)

    for j in range(X.shape[1]):
        diffs = []
        X_perm = X.copy()
        for _ in range(n_repeats):
            X_perm[:, j] = rng.permutation(X[:, j])
            perm_mse = float(np.mean((y - predict_fn(X_perm)) ** 2))
            diffs.append(perm_mse - baseline_mse)
        importances[j] = float(np.mean(diffs))
    return importances


def partial_dependence_1d_scratch(
    predict_fn, X: np.ndarray, col_idx: int, grid: np.ndarray
) -> np.ndarray:
    """Compute average prediction across X when feature col_idx is fixed to each grid value."""
    X = np.asarray(X, dtype=float)
    X_mod = X.copy()
    pdp = []
    for val in grid:
        X_mod[:, col_idx] = val
        pdp.append(float(np.mean(predict_fn(X_mod))))
    return np.asarray(pdp, dtype=float)

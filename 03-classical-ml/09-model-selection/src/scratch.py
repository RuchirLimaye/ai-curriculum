"""Track A: K-Fold Cross-Validation splitter and evaluator from scratch."""
import numpy as np


def kfold_indices(n: int, k: int = 5, seed: int | None = 42):
    """Return list of (train_idx, val_idx) pairs for k-fold CV."""
    idx = np.arange(n)
    if seed is not None:
        idx = np.random.default_rng(seed).permutation(n)
    folds = np.array_split(idx, k)
    splits = []
    for i in range(k):
        val_idx = folds[i]
        train_idx = np.concatenate([folds[j] for j in range(k) if j != i])
        splits.append((train_idx, val_idx))
    return splits


def cross_val_mse_scratch(X: np.ndarray, y: np.ndarray, fit_fn, pred_fn, k: int = 5, seed: int | None = 42):
    """Compute per-fold MSE scores using fit_fn(X_tr, y_tr) and pred_fn(model, X_val)."""
    scores = []
    for tr_idx, val_idx in kfold_indices(len(X), k=k, seed=seed):
        model = fit_fn(X[tr_idx], y[tr_idx])
        preds = pred_fn(model, X[val_idx])
        scores.append(float(np.mean((y[val_idx] - preds) ** 2)))
    return np.asarray(scores, dtype=float)

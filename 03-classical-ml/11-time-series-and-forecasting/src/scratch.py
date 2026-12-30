"""Track A: Lag feature construction and expanding-window time-series CV from scratch."""
import numpy as np


def create_lag_features(series: np.ndarray, lags: list[int]):
    """Build (X, y) using strictly past lags (k >= 1) so no future values leak."""
    s = np.asarray(series, dtype=float)
    max_lag = max(lags)
    rows = []
    targets = []
    for t in range(max_lag, len(s)):
        rows.append([s[t - k] for k in lags])
        targets.append(s[t])
    return np.asarray(rows, dtype=float), np.asarray(targets, dtype=float)


def expanding_window_cv_mse(
    X: np.ndarray, y: np.ndarray, fit_fn, pred_fn, n_splits: int = 4
) -> np.ndarray:
    """Walk-forward expanding-window CV ensuring max(train_idx) < min(val_idx)."""
    n = len(X)
    fold_size = n // (n_splits + 1)
    mses = []
    for i in range(1, n_splits + 1):
        split = i * fold_size
        end = (i + 1) * fold_size if i < n_splits else n
        X_tr, y_tr = X[:split], y[:split]
        X_val, y_val = X[split:end], y[split:end]
        model = fit_fn(X_tr, y_tr)
        preds = pred_fn(model, X_val)
        mses.append(float(np.mean((y_val - preds) ** 2)))
    return np.asarray(mses, dtype=float)

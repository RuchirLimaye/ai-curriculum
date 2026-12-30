"""Track A: Scalers, mean imputer, and cyclical encoder from scratch."""
import numpy as np


class StandardScalerScratch:
    def fit(self, X: np.ndarray):
        X = np.asarray(X, dtype=float)
        self.mean_ = X.mean(axis=0)
        self.std_ = np.where(X.std(axis=0) == 0, 1.0, X.std(axis=0))
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (np.asarray(X, dtype=float) - self.mean_) / self.std_


class MinMaxScalerScratch:
    def fit(self, X: np.ndarray):
        X = np.asarray(X, dtype=float)
        self.min_ = X.min(axis=0)
        span = X.max(axis=0) - self.min_
        self.span_ = np.where(span == 0, 1.0, span)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (np.asarray(X, dtype=float) - self.min_) / self.span_


def mean_imputer_scratch(X_train: np.ndarray, X_test: np.ndarray):
    """Impute NaNs using training-column means only."""
    X_tr = np.asarray(X_train, dtype=float).copy()
    X_te = np.asarray(X_test, dtype=float).copy()
    col_means = np.nanmean(X_tr, axis=0)
    for arr in (X_tr, X_te):
        inds = np.where(np.isnan(arr))
        arr[inds] = np.take(col_means, inds[1])
    return X_tr, X_te


def cyclical_encode(values: np.ndarray, period: float) -> np.ndarray:
    """Encode periodic values onto the unit circle [sin, cos]."""
    angles = 2.0 * np.pi * np.asarray(values, dtype=float) / period
    return np.column_stack([np.sin(angles), np.cos(angles)])

"""Synthetic datasets, splitting and scaling."""
from __future__ import annotations

import numpy as np


def make_regression(n: int = 200, d: int = 3, noise: float = 0.5, seed: int = 0):
    """y = X @ w + b + noise. Returns X, y, true_w, true_b."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, d))
    w = rng.uniform(-3, 3, d)
    b = 1.5
    y = X @ w + b + noise * rng.normal(size=n)
    return X, y, w, b


def make_blobs(n: int = 200, separation: float = 3.0, seed: int = 0):
    """Two Gaussian clusters in 2-D with labels 0/1."""
    rng = np.random.default_rng(seed)
    half = n // 2
    a = rng.normal(loc=(-separation / 2, 0), scale=1.0, size=(half, 2))
    b = rng.normal(loc=(separation / 2, 0), scale=1.0, size=(n - half, 2))
    X = np.vstack([a, b])
    y = np.r_[np.zeros(half, dtype=int), np.ones(n - half, dtype=int)]
    perm = rng.permutation(n)
    return X[perm], y[perm]


def make_spirals(n_per_class: int = 150, noise: float = 0.2, classes: int = 2, seed: int = 0):
    """Interleaved spirals: not linearly separable, needs a non-linear model."""
    rng = np.random.default_rng(seed)
    Xs, ys = [], []
    for c in range(classes):
        r = np.linspace(0.2, 1.0, n_per_class)
        theta = np.linspace(c * 2 * np.pi / classes, c * 2 * np.pi / classes + 3.5 * np.pi, n_per_class)
        theta = theta + noise * rng.normal(size=n_per_class)
        Xs.append(np.c_[r * np.sin(theta), r * np.cos(theta)])
        ys.append(np.full(n_per_class, c))
    X, y = np.vstack(Xs), np.concatenate(ys)
    perm = rng.permutation(len(y))
    return X[perm], y[perm]


def make_xor(n: int = 400, seed: int = 0):
    rng = np.random.default_rng(seed)
    X = rng.uniform(-1, 1, size=(n, 2))
    y = ((X[:, 0] > 0) ^ (X[:, 1] > 0)).astype(int)
    return X, y


def train_test_split(X: np.ndarray, y: np.ndarray, test_size: float = 0.25, seed: int = 0):
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(X))
    n_test = int(len(X) * test_size)
    test, train = idx[:n_test], idx[n_test:]
    return X[train], X[test], y[train], y[test]


class Standardizer:
    """Fit on TRAIN data only, then apply to train and test (avoids leakage)."""

    def fit(self, X: np.ndarray) -> Standardizer:
        self.mean_ = X.mean(axis=0)
        self.std_ = X.std(axis=0)
        self.std_[self.std_ == 0] = 1.0
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return (X - self.mean_) / self.std_

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        return self.fit(X).transform(X)

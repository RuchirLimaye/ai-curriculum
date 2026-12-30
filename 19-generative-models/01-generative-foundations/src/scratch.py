"""Track A: 2D Diagonal Gaussian Mixture Model (EM + ancestral sampling) in NumPy."""
import numpy as np


def _log_diag_gaussian(X: np.ndarray, mean: np.ndarray, var: np.ndarray) -> np.ndarray:
    d = X.shape[1]
    return -0.5 * (d * np.log(2.0 * np.pi) + np.sum(np.log(var)) + np.sum(((X - mean) ** 2) / var, axis=1))


def gmm_log_likelihood(X: np.ndarray, weights: np.ndarray, means: np.ndarray, vars_: np.ndarray) -> float:
    """Compute total log-likelihood log P(X) under a diagonal GMM."""
    log_probs = np.stack([np.log(weights[k] + 1e-12) + _log_diag_gaussian(X, means[k], vars_[k]) for k in range(len(weights))], axis=1)
    m = np.max(log_probs, axis=1, keepdims=True)
    return float(np.sum(m.squeeze(1) + np.log(np.sum(np.exp(log_probs - m), axis=1))))


def fit_gmm_em(X: np.ndarray, k: int = 3, steps: int = 40, seed: int = 42):
    """Fit a diagonal GMM using Expectation-Maximization."""
    rng = np.random.default_rng(seed)
    n, d = X.shape
    idx = rng.choice(n, size=k, replace=False)
    means = X[idx].copy()
    vars_ = np.ones((k, d)) * np.var(X, axis=0)
    weights = np.full(k, 1.0 / k)

    for _ in range(steps):
        log_resp = np.stack([np.log(weights[j] + 1e-12) + _log_diag_gaussian(X, means[j], vars_[j]) for j in range(k)], axis=1)
        m = np.max(log_resp, axis=1, keepdims=True)
        resp = np.exp(log_resp - m)
        resp /= np.sum(resp, axis=1, keepdims=True)

        nk = np.sum(resp, axis=0) + 1e-12
        weights = nk / n
        means = (resp.T @ X) / nk[:, None]
        for j in range(k):
            diff = X - means[j]
            vars_[j] = np.maximum((resp[:, j : j + 1].T @ (diff ** 2)).ravel() / nk[j], 1e-4)

    return weights, means, vars_


def sample_gmm(weights: np.ndarray, means: np.ndarray, vars_: np.ndarray, n: int = 200, seed: int = 0) -> np.ndarray:
    """Generate `n` new 2D samples via ancestral sampling."""
    rng = np.random.default_rng(seed)
    k, d = means.shape
    choices = rng.choice(k, size=n, p=weights / np.sum(weights))
    eps = rng.normal(size=(n, d))
    return means[choices] + np.sqrt(vars_[choices]) * eps

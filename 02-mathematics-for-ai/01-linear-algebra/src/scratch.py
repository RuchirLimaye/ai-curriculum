"""Track A: Dot product, Power Iteration, and PCA from scratch."""
import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Measure alignment between two vectors: (a . b) / (||a|| ||b||)."""
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0.0:
        return 0.0
    return float(np.dot(a, b) / denom)


def power_iteration(A: np.ndarray, num_iters: int = 100) -> tuple[float, np.ndarray]:
    """Find dominant eigenvalue and unit eigenvector of square matrix A."""
    n = A.shape[0]
    v = np.ones(n, dtype=float) / np.sqrt(n)
    for _ in range(num_iters):
        Av = A @ v
        norm = np.linalg.norm(Av)
        if norm == 0.0:
            break
        v = Av / norm
    eigenvalue = float(v @ (A @ v))
    return eigenvalue, v


def pca_scratch(X: np.ndarray, k: int = 2) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Project centered X onto top-k principal components via covariance eigendecomposition."""
    X_centered = X - np.mean(X, axis=0)
    cov = (X_centered.T @ X_centered) / (X.shape[0] - 1)
    eigvals, eigvecs = np.linalg.eigh(cov)
    idx = np.argsort(eigvals)[::-1][:k]
    components = eigvecs[:, idx].T
    explained_var = eigvals[idx]
    projected = X_centered @ components.T
    return projected, components, explained_var

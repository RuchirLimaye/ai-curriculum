"""Track A: PCA via covariance eigendecomposition from scratch."""
import numpy as np


def pca_scratch(X: np.ndarray, n_components: int):
    """Return (X_projected, components, explained_variance_ratio)."""
    X = np.asarray(X, dtype=float)
    X_centered = X - X.mean(axis=0, keepdims=True)
    cov = np.cov(X_centered, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(cov)
    idx = np.argsort(eigvals)[::-1]
    eigvals = np.maximum(eigvals[idx], 0.0)
    eigvecs = eigvecs[:, idx]

    components = eigvecs[:, :n_components].T
    X_proj = X_centered @ components.T
    total_var = float(np.sum(eigvals))
    explained_ratio = (
        eigvals[:n_components] / total_var if total_var > 0 else np.zeros(n_components)
    )
    return X_proj, components, explained_ratio

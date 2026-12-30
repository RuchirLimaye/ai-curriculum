"""Track A: Lloyd's K-Means clustering from scratch."""
import numpy as np


def compute_inertia(X: np.ndarray, centroids: np.ndarray, labels: np.ndarray) -> float:
    """Sum of squared distances from each point to its assigned centroid."""
    diffs = X - centroids[labels]
    return float(np.sum(diffs ** 2))


def kmeans_scratch(
    X: np.ndarray, k: int, max_iter: int = 100, seed: int = 42
):
    """Run Lloyd's K-Means and return (centroids, labels, inertia_history)."""
    X = np.asarray(X, dtype=float)
    rng = np.random.default_rng(seed)
    init_idx = rng.choice(len(X), size=k, replace=False)
    centroids = X[init_idx].copy()
    history: list[float] = []
    labels = np.zeros(len(X), dtype=int)

    for _ in range(max_iter):
        dists = np.linalg.norm(X[:, None, :] - centroids[None, :, :], axis=2)
        new_labels = np.argmin(dists, axis=1)
        history.append(compute_inertia(X, centroids, new_labels))
        new_centroids = np.array([
            X[new_labels == j].mean(axis=0) if np.any(new_labels == j) else centroids[j]
            for j in range(k)
        ])
        if np.allclose(new_centroids, centroids) and np.array_equal(new_labels, labels):
            labels = new_labels
            centroids = new_centroids
            break
        labels = new_labels
        centroids = new_centroids

    return centroids, labels, history

"""Boss Fight starter: 2D Density Sampler."""
import numpy as np


def fit_and_sample(X: np.ndarray, k: int = 3, n_samples: int = 200) -> tuple[float, np.ndarray]:
    """Fit a k-component GMM on X and return (total_log_likelihood, samples)."""
    raise NotImplementedError("Implement GMM fitting and ancestral sampling here!")

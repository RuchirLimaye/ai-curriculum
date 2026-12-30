"""Boss Fight starter: low-rank SVD compression."""
import numpy as np


def reconstruct_rank_k(A: np.ndarray, k: int) -> np.ndarray:
    """Return the rank-k SVD approximation of matrix A."""
    raise NotImplementedError("Compute SVD and reconstruct using top-k singular triplets!")


def min_rank_for_energy(A: np.ndarray, target_energy: float = 0.90) -> int:
    """Return the smallest rank k whose top-k singular values capture >= target_energy."""
    raise NotImplementedError("Use cumulative sum of squared singular values!")

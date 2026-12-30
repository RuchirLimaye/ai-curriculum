"""Boss Fight starter: critical point & saddle classifier."""
import numpy as np


def analyze_critical_points(f, candidates: list[np.ndarray]) -> list[str]:
    """For each 2D point, return 'non-critical', 'minimum', 'maximum', or 'saddle'."""
    raise NotImplementedError("Check gradient norm first, then classify via Hessian eigenvalues!")

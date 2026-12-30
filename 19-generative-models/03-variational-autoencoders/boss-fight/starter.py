"""Boss Fight starter: Arcade A6 Latent Walk."""
from typing import Callable
import numpy as np


def latent_interpolation(
    decoder_fn: Callable[[np.ndarray], np.ndarray],
    z_start: np.ndarray,
    z_end: np.ndarray,
    steps: int = 8,
) -> np.ndarray:
    """Return decoded trajectory of shape (steps, D) walking from z_start to z_end."""
    raise NotImplementedError("Implement latent walk interpolation here!")

"""Boss Fight starter: 2D DDPM Denoiser."""
import numpy as np


def forward_and_reverse_check(
    x0: np.ndarray,
    t: int,
    betas: np.ndarray,
    alphas: np.ndarray,
    alpha_bars: np.ndarray,
    eps: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (x_t, x_{t-1_mean}) using exact DDPM forward and reverse equations."""
    raise NotImplementedError("Implement DDPM forward jump and reverse mean step here!")

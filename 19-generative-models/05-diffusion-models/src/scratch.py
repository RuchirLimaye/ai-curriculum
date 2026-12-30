"""Track A: DDPM linear noise schedule, forward q_sample, and reverse p_sample_step in NumPy."""
import numpy as np


def make_noise_schedule(T: int = 40, beta_start: float = 1e-3, beta_end: float = 0.2):
    """Return (betas, alphas, alpha_bars) of length T."""
    betas = np.linspace(beta_start, beta_end, T)
    alphas = 1.0 - betas
    alpha_bars = np.cumprod(alphas)
    return betas, alphas, alpha_bars


def q_sample(x0: np.ndarray, t: int, alpha_bars: np.ndarray, eps: np.ndarray | None = None, seed: int = 0) -> np.ndarray:
    """Closed-form forward diffusion jump from x_0 to x_t."""
    if eps is None:
        eps = np.random.default_rng(seed).normal(size=x0.shape)
    ab = alpha_bars[t]
    return np.sqrt(ab) * x0 + np.sqrt(1.0 - ab) * eps


def p_sample_step(
    x_t: np.ndarray,
    t: int,
    eps_pred: np.ndarray,
    betas: np.ndarray,
    alphas: np.ndarray,
    alpha_bars: np.ndarray,
    z: np.ndarray | None = None,
) -> np.ndarray:
    """One reverse DDPM step from x_t to x_{t-1}."""
    beta_t = betas[t]
    alpha_t = alphas[t]
    ab_t = alpha_bars[t]
    mean = (1.0 / np.sqrt(alpha_t)) * (x_t - (beta_t / np.sqrt(1.0 - ab_t)) * eps_pred)
    if t == 0:
        return mean
    if z is None:
        z = np.zeros_like(x_t)
    return mean + np.sqrt(beta_t) * z

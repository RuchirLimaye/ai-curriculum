"""Track A: Reparameterization trick, closed-form Gaussian KL, and ELBO in NumPy."""
import numpy as np


def reparameterize(mu: np.ndarray, log_var: np.ndarray, eps: np.ndarray | None = None, seed: int = 0) -> np.ndarray:
    """Sample z = mu + exp(0.5 * log_var) * eps."""
    if eps is None:
        eps = np.random.default_rng(seed).normal(size=mu.shape)
    std = np.exp(0.5 * log_var)
    return mu + std * eps


def kl_divergence_gaussian(mu: np.ndarray, log_var: np.ndarray) -> float:
    """Closed-form D_KL(N(mu, diag(exp(log_var))) || N(0, I)), summed over latent dims, averaged over batch."""
    kl_per_sample = -0.5 * np.sum(1.0 + log_var - mu ** 2 - np.exp(log_var), axis=-1)
    return float(np.mean(kl_per_sample))


def elbo_loss(
    x: np.ndarray, x_hat: np.ndarray, mu: np.ndarray, log_var: np.ndarray, beta: float = 1.0
) -> tuple[float, float, float]:
    """Return (total_negative_elbo, recon_mse, kl) averaged over batch."""
    recon = float(np.mean(np.sum((x - x_hat) ** 2, axis=-1)))
    kl = kl_divergence_gaussian(mu, log_var)
    return recon + beta * kl, recon, kl

"""Track A: Optimal discriminator, minimax vs non-saturating GAN loss, and JSD."""
import numpy as np


def optimal_discriminator(p_data: np.ndarray, p_gen: np.ndarray) -> np.ndarray:
    """Compute D*(x) = p_data / (p_data + p_gen)."""
    return p_data / (p_data + p_gen + 1e-12)


def discriminator_loss(d_real: np.ndarray, d_fake: np.ndarray) -> float:
    """Binary cross-entropy loss minimized by D: -E[log D(x)] - E[log(1 - D(G(z)))]."""
    eps = 1e-12
    return float(-np.mean(np.log(d_real + eps)) - np.mean(np.log(1.0 - d_fake + eps)))


def generator_loss(d_fake: np.ndarray, non_saturating: bool = True) -> float:
    """Generator loss: -log(D(G(z))) (non-saturating) or log(1 - D(G(z))) (minimax)."""
    eps = 1e-12
    if non_saturating:
        return float(-np.mean(np.log(d_fake + eps)))
    return float(np.mean(np.log(1.0 - d_fake + eps)))


def jensen_shannon_divergence(p: np.ndarray, q: np.ndarray) -> float:
    """Compute JSD(p || q) = 0.5 * KL(p || m) + 0.5 * KL(q || m) in nats."""
    eps = 1e-12
    p = p / np.sum(p)
    q = q / np.sum(q)
    m = 0.5 * (p + q)
    kl_pm = np.sum(np.where(p > 0, p * np.log((p + eps) / (m + eps)), 0.0))
    kl_qm = np.sum(np.where(q > 0, q * np.log((q + eps) / (m + eps)), 0.0))
    return float(0.5 * (kl_pm + kl_qm))

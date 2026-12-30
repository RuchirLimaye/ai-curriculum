"""Track A: REINFORCE advantages, PPO clipped surrogate loss, and RLHF KL reward."""
import numpy as np


def compute_advantages(rewards: list[float], gamma: float = 0.99, normalize: bool = True) -> np.ndarray:
    """Compute discounted returns and subtract mean baseline (standardized advantages)."""
    G = np.zeros(len(rewards), dtype=float)
    running = 0.0
    for t in reversed(range(len(rewards))):
        running = rewards[t] + gamma * running
        G[t] = running
    adv = G - np.mean(G)
    if normalize and len(adv) > 1:
        adv = adv / (np.std(adv) + 1e-8)
    return adv


def ppo_clipped_loss(ratios: np.ndarray, advantages: np.ndarray, eps_clip: float = 0.2) -> float:
    """Compute PPO-Clip loss = -mean(min(r * A, clip(r, 1-eps, 1+eps) * A))."""
    unclipped = ratios * advantages
    clipped = np.clip(ratios, 1.0 - eps_clip, 1.0 + eps_clip) * advantages
    return float(-np.mean(np.minimum(unclipped, clipped)))


def rlhf_reward_with_kl(
    rm_scores: np.ndarray, logp_policy: np.ndarray, logp_ref: np.ndarray, beta: float = 0.1
) -> np.ndarray:
    """Compute KL-regularized RLHF reward: R_phi - beta * (log pi - log pi_ref)."""
    kl_est = logp_policy - logp_ref
    return rm_scores - beta * kl_est

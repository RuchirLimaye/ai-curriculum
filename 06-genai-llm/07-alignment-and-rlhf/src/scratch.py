"""Scratch implementations of RLHF reward loss, KL penalty, PPO clip, and DPO loss."""
import numpy as np


def _log_sigmoid(x: np.ndarray | float) -> np.ndarray | float:
    """Numerically stable log(sigmoid(x)) = -logaddexp(0, -x)."""
    return -np.logaddexp(0.0, -np.asarray(x, dtype=float))


def reward_model_loss(r_chosen: np.ndarray, r_rejected: np.ndarray) -> float:
    """Pairwise Bradley-Terry reward model loss: -mean(log sigmoid(r_w - r_l))."""
    diff = np.asarray(r_chosen, dtype=float) - np.asarray(r_rejected, dtype=float)
    return float(-np.mean(_log_sigmoid(diff)))


def kl_penalized_reward(
    rm_score: np.ndarray,
    log_pi: np.ndarray,
    log_ref: np.ndarray,
    beta: float = 0.1,
) -> np.ndarray:
    """Compute r_total = rm_score - beta * (log_pi - log_ref)."""
    kl = np.asarray(log_pi, dtype=float) - np.asarray(log_ref, dtype=float)
    return np.asarray(rm_score, dtype=float) - beta * kl


def ppo_clipped_objective(ratio: np.ndarray, advantage: np.ndarray, eps: float = 0.2) -> float:
    """Mean clipped PPO surrogate objective: mean(min(r*A, clip(r, 1-eps, 1+eps)*A))."""
    r = np.asarray(ratio, dtype=float)
    adv = np.asarray(advantage, dtype=float)
    unclipped = r * adv
    clipped = np.clip(r, 1.0 - eps, 1.0 + eps) * adv
    return float(np.mean(np.minimum(unclipped, clipped)))


def dpo_loss(
    log_pi_w: np.ndarray,
    log_ref_w: np.ndarray,
    log_pi_l: np.ndarray,
    log_ref_l: np.ndarray,
    beta: float = 0.1,
) -> float:
    """Direct Preference Optimization (DPO) loss over chosen (w) and rejected (l) log-probs."""
    margin_w = np.asarray(log_pi_w, dtype=float) - np.asarray(log_ref_w, dtype=float)
    margin_l = np.asarray(log_pi_l, dtype=float) - np.asarray(log_ref_l, dtype=float)
    logits = beta * (margin_w - margin_l)
    return float(-np.mean(_log_sigmoid(logits)))

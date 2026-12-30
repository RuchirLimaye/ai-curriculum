"""Boss Fight starter: PPO Clipped Surrogate Objective."""
import numpy as np


def ppo_objective(ratios: np.ndarray, advantages: np.ndarray, eps_clip: float = 0.2) -> float:
    """Return mean(min(r * A, clip(r, 1 - eps, 1 + eps) * A))."""
    raise NotImplementedError("Implement PPO clipped surrogate objective here!")

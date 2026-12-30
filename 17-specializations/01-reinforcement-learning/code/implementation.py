def ppo_clipped_surrogate(ratio: float, advantage: float, eps: float = 0.2) -> float:
    clipped = max(1.0 - eps, min(1.0 + eps, ratio))
    return min(ratio * advantage, clipped * advantage)

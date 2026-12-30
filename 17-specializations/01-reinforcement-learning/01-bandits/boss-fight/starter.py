"""Boss Fight starter: Adaptive Bandit Agent."""
from typing import Callable


def solve_bandit(pull_fn: Callable[[int], float], n_arms: int, steps: int = 500) -> float:
    """Interact with pull_fn(arm_idx) for `steps` pulls and return mean reward."""
    raise NotImplementedError("Implement your UCB1 or eps-greedy bandit agent here!")

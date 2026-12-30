"""Boss Fight starter: Tabular MDP Solver."""
import numpy as np


def solve_mdp(P: np.ndarray, R: np.ndarray, gamma: float = 0.9) -> tuple[np.ndarray, np.ndarray]:
    """Return (V_star, pi_star) for tabular MDP (P, R)."""
    raise NotImplementedError("Implement Value Iteration or Policy Iteration here!")

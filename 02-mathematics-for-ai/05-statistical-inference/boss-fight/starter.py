"""Boss Fight starter: permutation A/B test judge."""
import numpy as np


def ab_test_decision(
    control: np.ndarray, treatment: np.ndarray, alpha: float = 0.05, n_perm: int = 2000, seed: int = 0
) -> tuple[float, float, bool]:
    """Return (t_stat, p_value, reject_h0) comparing treatment vs control."""
    raise NotImplementedError("Compute Welch t-stat and two-sided permutation p-value!")

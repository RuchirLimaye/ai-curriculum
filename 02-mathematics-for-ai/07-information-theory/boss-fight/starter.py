"""Boss Fight starter: minimize Forward KL or Reverse KL."""
import numpy as np


def fit_kl_distribution(
    p_target: np.ndarray, mode: str = "forward", steps: int = 300, lr: float = 0.2
) -> np.ndarray:
    """Return learned distribution Q = softmax(theta) minimizing D_KL(P||Q) or D_KL(Q||P)."""
    raise NotImplementedError("Optimize logits theta with gradient descent to minimize KL!")

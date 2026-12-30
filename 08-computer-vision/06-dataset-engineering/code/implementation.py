def class_weights_inverse_freq(counts: dict[str, int]) -> dict[str, float]:
    total = sum(counts.values())
    k = len(counts)
    if total == 0 or k == 0:
        raise ValueError("Empty counts")
    return {cls: total / (k * c) for cls, c in counts.items() if c > 0}

import math
def uncertainty_entropy(probs: list[float]) -> float:
    return -sum(p * math.log(p) for p in probs if p > 0.0)

def select_active_learning_batch(pool_probs: list[list[float]], k: int) -> list[int]:
    if k < 0:
        raise ValueError("k must be >= 0")
    scored = sorted(enumerate(pool_probs), key=lambda t: uncertainty_entropy(t[1]), reverse=True)
    return [idx for idx, _ in scored[:k]]

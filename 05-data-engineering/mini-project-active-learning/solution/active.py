"""Reference solution."""
import math
def select_for_labeling(pool_probs: list[list[float]], train_groups: set[str], pool_groups: list[str], k: int) -> list[int]:
    if len(pool_probs) != len(pool_groups) or k < 0:
        raise ValueError("Invalid pool inputs")
    eligible = [(i, -sum(p*math.log(p) for p in probs if p > 0.0)) for i, (probs, g) in enumerate(zip(pool_probs, pool_groups)) if g not in train_groups]
    eligible.sort(key=lambda t: t[1], reverse=True)
    return [i for i, _ in eligible[:k]]

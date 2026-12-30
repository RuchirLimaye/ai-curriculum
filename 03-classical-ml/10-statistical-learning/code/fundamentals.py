import math
def hoeffding_bound(num_hypotheses: int, n_samples: int, delta: float = 0.05) -> float:
    if num_hypotheses < 1 or n_samples < 1 or not (0.0 < delta < 1.0):
        raise ValueError("Invalid bound parameters")
    return math.sqrt((math.log(num_hypotheses) + math.log(2.0 / delta)) / (2.0 * n_samples))

import math
from .fundamentals import hoeffding_bound
def min_samples_for_epsilon(num_hypotheses: int, epsilon: float, delta: float = 0.05) -> int:
    if epsilon <= 0:
        raise ValueError("epsilon must be positive")
    return math.ceil((math.log(num_hypotheses) + math.log(2.0 / delta)) / (2.0 * epsilon * epsilon))

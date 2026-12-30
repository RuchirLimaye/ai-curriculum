def ate_ipw(treatments: list[int], outcomes: list[float], propensities: list[float]) -> float:
    if not (len(treatments) == len(outcomes) == len(propensities)) or not treatments:
        raise ValueError("Invalid causal inputs")
    total = 0.0
    for t, y, e in zip(treatments, outcomes, propensities):
        if not (0.0 < e < 1.0):
            raise ValueError("Propensity must be in (0, 1)")
        total += (y / e) if t == 1 else (-y / (1.0 - e))
    return total / len(treatments)

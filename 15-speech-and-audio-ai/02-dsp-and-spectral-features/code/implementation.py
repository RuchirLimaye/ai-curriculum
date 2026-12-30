from .fundamentals import hz_to_mel
def pre_emphasis(x: list[float], coeff: float = 0.97) -> list[float]:
    if not x:
        return []
    return [x[0]] + [x[i] - coeff * x[i - 1] for i in range(1, len(x))]

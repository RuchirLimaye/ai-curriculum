import math
def fit_standardizer(xs: list[float]) -> tuple[float, float]:
    if not xs:
        raise ValueError("Empty input")
    mu = sum(xs) / len(xs)
    std = math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))
    return mu, (std if std > 0 else 1.0)

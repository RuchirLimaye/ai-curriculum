from .fundamentals import fit_standardizer
def transform_standardizer(xs: list[float], mu: float, std: float) -> list[float]:
    if std <= 0:
        raise ValueError("std must be positive")
    return [(x - mu) / std for x in xs]

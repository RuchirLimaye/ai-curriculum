import math
def layernorm(x: list[float], eps: float = 1e-5) -> list[float]:
    if not x:
        raise ValueError("Empty vector")
    mu = sum(x) / len(x)
    var = sum((v - mu) ** 2 for v in x) / len(x)
    inv_std = 1.0 / math.sqrt(var + eps)
    return [(v - mu) * inv_std for v in x]

def rmsnorm(x: list[float], eps: float = 1e-5) -> list[float]:
    if not x:
        raise ValueError("Empty vector")
    rms = math.sqrt(sum(v * v for v in x) / len(x) + eps)
    return [v / rms for v in x]

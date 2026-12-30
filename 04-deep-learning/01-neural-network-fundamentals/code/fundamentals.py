import math
def relu(z: float) -> float:
    return z if z > 0.0 else 0.0
def gelu(z: float) -> float:
    return 0.5 * z * (1.0 + math.erf(z / math.sqrt(2.0)))

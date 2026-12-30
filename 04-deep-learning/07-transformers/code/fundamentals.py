import math
def sinusoidal_pe(pos: int, d_model: int) -> list[float]:
    if d_model % 2 != 0 or d_model <= 0:
        raise ValueError("d_model must be positive and even")
    pe = []
    for i in range(d_model // 2):
        angle = pos / (10000.0 ** (2.0 * i / d_model))
        pe.extend([math.sin(angle), math.cos(angle)])
    return pe

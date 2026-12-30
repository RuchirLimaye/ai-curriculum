def dequantize_int8(qs: list[int], scale: float) -> list[float]:
    return [q * scale for q in qs]

def symmetric_int8_quantize(xs: list[float]) -> tuple[list[int], float]:
    if not xs:
        raise ValueError("Empty tensor")
    max_abs = max(abs(x) for x in xs)
    scale = (max_abs / 127.0) if max_abs > 0 else 1.0
    qs = [max(-128, min(127, round(x / scale))) for x in xs]
    return qs, scale

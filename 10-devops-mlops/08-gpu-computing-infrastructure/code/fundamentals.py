def arithmetic_intensity(flops: float, bytes_transferred: float) -> float:
    if bytes_transferred <= 0 or flops < 0:
        raise ValueError("Invalid FLOPs or bytes")
    return flops / bytes_transferred

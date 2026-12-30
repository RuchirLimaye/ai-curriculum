def backoff_cap(attempt: int, base: float = 0.5, cap: float = 16.0) -> float:
    if attempt < 0:
        raise ValueError("attempt must be >= 0")
    return min(cap, base * (2 ** attempt))

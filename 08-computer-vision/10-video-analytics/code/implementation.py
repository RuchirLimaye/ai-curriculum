def temporal_hysteresis(detections: list[bool], window: int = 5, min_hits: int = 3) -> bool:
    if window <= 0 or min_hits <= 0:
        raise ValueError("Invalid window/min_hits")
    recent = detections[-window:]
    return sum(1 for d in recent if d) >= min_hits

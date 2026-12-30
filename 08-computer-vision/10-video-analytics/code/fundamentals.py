def frame_budget_ms(fps: float, num_streams: int = 1) -> float:
    if fps <= 0 or num_streams <= 0:
        raise ValueError("fps and num_streams must be positive")
    return 1000.0 / (fps * num_streams)

def meets_realtime_deadline(sense_ms: float, infer_ms: float, actuate_ms: float, period_ms: float) -> bool:
    if period_ms <= 0:
        raise ValueError("period_ms must be positive")
    return (sense_ms + infer_ms + actuate_ms) <= period_ms

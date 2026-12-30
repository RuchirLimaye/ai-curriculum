def real_time_factor(compute_sec: float, audio_duration_sec: float) -> float:
    if audio_duration_sec <= 0 or compute_sec < 0:
        raise ValueError("Invalid durations")
    return compute_sec / audio_duration_sec

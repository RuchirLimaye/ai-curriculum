def estimate_mel_frames(audio_duration_sec: float, sample_rate_hz: int = 22050, hop_length: int = 256) -> int:
    if audio_duration_sec < 0 or sample_rate_hz <= 0 or hop_length <= 0:
        raise ValueError("Invalid parameters")
    return int((audio_duration_sec * sample_rate_hz) // hop_length)

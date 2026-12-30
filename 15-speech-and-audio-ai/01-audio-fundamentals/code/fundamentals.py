import math
def nyquist_frequency(sample_rate_hz: float) -> float:
    if sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be positive")
    return sample_rate_hz / 2.0

def pcm16_quantize(samples: list[float]) -> list[int]:
    return [max(-32768, min(32767, round(max(-1.0, min(1.0, s)) * 32767))) for s in samples]

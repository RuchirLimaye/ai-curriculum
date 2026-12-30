import math
def frame_rms(samples: list[float]) -> float:
    if not samples:
        raise ValueError("Empty frame")
    return math.sqrt(sum(s * s for s in samples) / len(samples))

def energy_vad(frames: list[list[float]], thresh: float = 0.02) -> list[bool]:
    return [frame_rms(f) >= thresh for f in frames]

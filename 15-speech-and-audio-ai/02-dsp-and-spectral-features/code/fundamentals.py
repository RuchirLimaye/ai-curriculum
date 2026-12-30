import math
def hz_to_mel(hz: float) -> float:
    if hz < 0:
        raise ValueError("Frequency must be >= 0")
    return 2595.0 * math.log10(1.0 + hz / 700.0)

def dft_magnitudes(x: list[float]) -> list[float]:
    if not x:
        raise ValueError("Empty signal")
    n = len(x)
    mags = []
    for k in range(n // 2 + 1):
        re = sum(x[t] * math.cos(2.0 * math.pi * k * t / n) for t in range(n))
        im = -sum(x[t] * math.sin(2.0 * math.pi * k * t / n) for t in range(n))
        mags.append(math.hypot(re, im))
    return mags

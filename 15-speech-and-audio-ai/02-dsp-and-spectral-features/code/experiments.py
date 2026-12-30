import math
from .fundamentals import hz_to_mel, dft_magnitudes
if __name__ == "__main__":
    # 1-cycle sine in 8 samples -> peak at bin 1
    sig = [math.sin(2 * math.pi * n / 8) for n in range(8)]
    print({"mel_700hz": round(hz_to_mel(700.0), 2), "dft_bins": [round(v, 3) for v in dft_magnitudes(sig)]})

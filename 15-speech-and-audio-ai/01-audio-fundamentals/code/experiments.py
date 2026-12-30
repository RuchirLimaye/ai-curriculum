from .fundamentals import nyquist_frequency, pcm16_quantize
from .implementation import check_aliasing, pcm_bitrate_bps
if __name__ == "__main__":
    print({"nyquist_16k": nyquist_frequency(16000), "aliased_9k": check_aliasing(9000, 16000), "pcm16": pcm16_quantize([-1.0, 0.0, 1.0]), "kbps": pcm_bitrate_bps(16000, 16, 1) / 1000})

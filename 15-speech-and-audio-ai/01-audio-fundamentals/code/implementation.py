from .fundamentals import nyquist_frequency
def check_aliasing(signal_freq_hz: float, sample_rate_hz: float) -> bool:
    return signal_freq_hz >= nyquist_frequency(sample_rate_hz)

def pcm_bitrate_bps(sample_rate_hz: int, bit_depth: int, channels: int = 1) -> int:
    if sample_rate_hz <= 0 or bit_depth <= 0 or channels <= 0:
        raise ValueError("Invalid audio format parameters")
    return sample_rate_hz * bit_depth * channels

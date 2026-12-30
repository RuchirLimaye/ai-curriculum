def roofline_tflops(peak_tflops: float, bandwidth_tb_s: float, intensity: float) -> float:
    if peak_tflops <= 0 or bandwidth_tb_s <= 0 or intensity < 0:
        raise ValueError("Invalid hardware parameters")
    return min(peak_tflops, intensity * bandwidth_tb_s)

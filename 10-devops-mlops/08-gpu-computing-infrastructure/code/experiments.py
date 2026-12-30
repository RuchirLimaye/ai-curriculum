from .fundamentals import arithmetic_intensity
from .implementation import roofline_tflops
if __name__ == "__main__":
    i = arithmetic_intensity(2e9, 2e9)
    print({"decode_intensity": i, "h100_tflops": roofline_tflops(989.0, 3.35, i)})

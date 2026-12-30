from .fundamentals import symmetric_int8_quantize
from .implementation import dequantize_int8
if __name__ == "__main__":
    qs, s = symmetric_int8_quantize([0.0, 6.35, -12.7])
    print({"qs": qs, "scale": s, "deq": dequantize_int8(qs, s)})

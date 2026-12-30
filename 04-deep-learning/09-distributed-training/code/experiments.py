from .fundamentals import mixed_precision_adam_bytes
from .implementation import pipeline_bubble_fraction
if __name__ == "__main__":
    print({
        "7b_zero0_gb": round(mixed_precision_adam_bytes(7_000_000_000, 8, 0) / 1e9, 2),
        "7b_zero3_gb": round(mixed_precision_adam_bytes(7_000_000_000, 8, 3) / 1e9, 2),
        "bubble_4p_16m": round(pipeline_bubble_fraction(4, 16), 4),
    })

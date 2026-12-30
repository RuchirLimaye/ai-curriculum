from .fundamentals import effective_batch_size
from .implementation import scaled_accum_losses
if __name__ == "__main__":
    print({"eff_batch": effective_batch_size(8, 4, 2), "accum_sum": sum(scaled_accum_losses([2.0, 4.0], 2))})

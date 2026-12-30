# 08 - Numerical Computing — Solutions

## Part A
1. BF16 has 8 exponent bits (same dynamic range as FP32 up to $3.4\times 10^{38}$), avoiding FP16 overflow at 65,504 without needing dynamic loss scaling.
2. $(10^9 + 1)^2 \approx 10^{18}$ exceeds float64's 53-bit mantissa precision ($\sim 9\times 10^{15}$), rounding away the $+1, +2, +3$ variance signal.

## Part B
2. $m = -1000.0 \implies z_i - m = 0.0 \implies e^0 = 1.0 \implies [0.5, 0.5]$ with zero underflow!

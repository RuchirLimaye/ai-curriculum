# 08 - Numerical Computing — Cheatsheet

- **Float64 / Float32 / FP16 / BF16:** BF16 has FP32 range (8 exp bits); FP16 overflows at 65,504
- **Log-Sum-Exp:** $m + \log\sum e^{z_i - m}$ with $m = \max_i z_i$
- **Welford Variance:** Single-pass centered update avoids $\mathbb{E}[X^2] - \mathbb{E}[X]^2$ cancellation

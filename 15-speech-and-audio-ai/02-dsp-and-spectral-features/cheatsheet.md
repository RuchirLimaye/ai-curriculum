# 02 - DSP & Spectral Features — Cheatsheet

- **DFT:** $X[k] = \sum_{n=0}^{N-1} x[n] e^{-j 2\pi k n / N}$.
- **Mel scale:** $m = 2595 \log_{10}(1 + f / 700)$.
- **Pre-emphasis:** $y[n] = x[n] - \alpha x[n-1]$ ($\alpha \approx 0.97$).

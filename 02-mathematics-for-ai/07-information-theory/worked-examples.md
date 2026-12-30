# 07 - Information Theory — Worked Examples

## Example 1: Entropy, Cross-Entropy & KL Divergence
Let $p = [0.5, 0.5]$ and $q = [0.9, 0.1]$ (natural log, nats):
- $H(p) = -0.5\ln(0.5) - 0.5\ln(0.5) = \ln 2 \approx 0.6931$.
- $H(p, q) = -0.5\ln(0.9) - 0.5\ln(0.1) = 0.0527 + 1.1513 = 1.2040$.
- $D_{\text{KL}}(p \| q) = H(p, q) - H(p) = 1.2040 - 0.6931 = 0.5108 > 0$.

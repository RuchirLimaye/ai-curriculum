# 08 - Feature Engineering — Worked Examples

## Leak-Free Standardization
Train `[0, 2]` -> $\mu=1, \sigma=1$. Applying to test `[4]` gives `(4 - 1)/1 = 3.0` (never recompute $\mu, \sigma$ on test!).

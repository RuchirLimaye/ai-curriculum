# 08 - Numerical Computing — Worksheet

## Part A: Concepts
1. Why is BF16 preferred over FP16 for training large language models?
2. Why does `sum(x^2)/n - (sum(x)/n)^2` lose precision when values have a large mean and small variance?

## Part B: Coding & Debugging
1. Run `python3 -m code.experiments` and compare `naive_var` vs `welford_var` on `[1e9+1, 1e9+2, 1e9+3]`.
2. What happens if `stable_softmax` receives `[-1000.0, -1000.0]`? Trace it step by step.

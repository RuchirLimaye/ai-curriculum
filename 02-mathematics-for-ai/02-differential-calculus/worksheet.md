# 02 - Differential Calculus — Worksheet

## Part A: Concepts
1. Why does sigmoid cause vanishing gradients in deep networks when $|z| > 5$?
2. Why does central difference outperform forward difference for gradient checking?
3. What happens to finite differences if $h = 10^{-16}$ in IEEE 754 float64?

## Part B: Hand Calculations
1. Compute $\frac{d}{dx} \ln(1 + e^x)$ and simplify it in terms of $\sigma(x)$.
2. Trace forward and backward values of `Scalar` for $y = (x + 2)(x \cdot 3)$ at $x = 1$.

## Part C: Coding & Debugging
1. In `code/fundamentals.py`, why does `sigmoid(z)` branch on `z >= 0`?
2. Run `python3 -m code.experiments` and identify which `h` minimizes error.

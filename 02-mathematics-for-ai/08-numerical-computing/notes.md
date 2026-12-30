# 08 - Numerical Computing — Notes

## 1. Problem Statement
Prevent overflow, underflow, catastrophic cancellation, and ill-conditioned matrix failures in AI implementations.

## 2. Prerequisites
[01-linear-algebra](../01-linear-algebra/README.md)

## 3. Intuitive Explanation
Computers approximate real numbers with finite-precision IEEE 754 floats. Naive formulas like $\sum e^{z_i}$ overflow at $z=710$ in float64 (and $z=89$ in float32); shifting by $\max(z)$ makes softmax and log-sum-exp exact and stable.

## 4. Formal Definition
- **Machine epsilon ($\epsilon_{\text{mach}}$):** $\approx 2.22 \times 10^{-16}$ (float64), $1.19 \times 10^{-7}$ (float32), $9.77 \times 10^{-4}$ (float16).
- **Log-Sum-Exp:** $\log\sum_i e^{z_i} = m + \log\sum_i e^{z_i - m}$ where $m = \max_i z_i$.
- **Condition number:** $\kappa(A) = \sigma_{\max}(A) / \sigma_{\min}(A)$.

## 5. Mathematical Derivation
### Log-Sum-Exp Shift Invariance
Let $m = \max_i z_i$. Then:
$$\log\sum_i e^{z_i} = \log\left(e^m \sum_i e^{z_i - m}\right) = m + \log\sum_i e^{z_i - m}.$$
Since $z_i - m \le 0$, $e^{z_i - m} \in (0, 1]$, eliminating overflow, and at least one term equals $e^0 = 1$, preventing underflow to $\log(0) = -\infty$.

### Detailed Mechanics
1. **IEEE 754 Representation:** Float32 has 1 sign bit, 8 exponent bits, 23 mantissa bits (max $\approx 3.4\times 10^{38}$, precision $\sim 7$ decimal digits). BF16 keeps 8 exponent bits (same range as FP32!) with 7 mantissa bits—making it vastly safer than FP16 (5 exponent bits, max 65504) for LLM training.
2. **Catastrophic Cancellation:** Subtracting two nearly equal large numbers destroys significant digits (e.g., $\text{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$ fails when $X \approx 10^9 + \epsilon$). Welford's online algorithm maintains centered deviations cleanly.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
For $z = [1000, 1001]$: naive `exp(1000)` raises `OverflowError`; shifted `1001 + log(exp(-1) + exp(0)) = 1001.31326`.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Stable softmax & cross-entropy in transformers, mixed-precision training (FP16/BF16 loss scaling), numerical gradient checking.

## 9. Limitations & Failure Modes
FP16 has only 5 exponent bits (max 65504) and overflows easily without BF16 or dynamic loss scaling.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Higham, *Accuracy and Stability of Numerical Algorithms*; Goldberg, *What Every Computer Scientist Should Know About Floating-Point Arithmetic*.

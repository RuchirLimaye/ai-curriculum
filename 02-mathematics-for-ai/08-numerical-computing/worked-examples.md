# 08 - Numerical Computing — Worked Examples

## Example 1: Log-Sum-Exp Overflow Prevention
Compute $\log(e^{1000} + e^{1001})$:
- Naive: `math.exp(1000)` raises `OverflowError` ($> 1.797 \times 10^{308}$).
- Shifted ($m = 1001$): $1001 + \ln(e^{-1} + e^0) = 1001 + \ln(1.367879) = 1001.313262$.

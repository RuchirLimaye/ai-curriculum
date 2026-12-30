# 04 - Tree-Based Models — Worked Examples

## Gini Split Gain
Parent `[0, 0, 1, 1]` has $G = 1 - (0.5^2 + 0.5^2) = 0.5$. Splitting at $x \le 2$ gives pure left `[0, 0]` ($G=0$) and pure right `[1, 1]` ($G=0$), so $\Delta G = 0.5 - 0 = 0.5$.

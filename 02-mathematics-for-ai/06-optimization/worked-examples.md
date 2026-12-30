# 06 - Optimization — Worked Examples

## Example 1: 2 Steps of Gradient Descent on $f(x) = (x - 3)^2$
Start at $x_0 = 0$, $\eta = 0.2$, $f'(x) = 2(x - 3)$:
- Step 0: $g_0 = 2(0 - 3) = -6 \implies x_1 = 0 - 0.2(-6) = 1.2$.
- Step 1: $g_1 = 2(1.2 - 3) = -3.6 \implies x_2 = 1.2 - 0.2(-3.6) = 1.92$.
Notice error shrinks by factor $(1 - 2\eta) = 0.6$ each step!

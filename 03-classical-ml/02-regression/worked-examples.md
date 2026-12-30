# 02 - Regression — Worked Examples

## Fitting $y = 2x + 1$ with Gradient Descent
At $w=0, b=0$ on $x=[0,1,2,3], y=[1,3,5,7]$:
- $\hat{y} = [0,0,0,0]$, errors $\hat{y}-y = [-1,-3,-5,-7]$.
- $dw = \frac{2}{4}(0(-1)+1(-3)+2(-5)+3(-7)) = -17$, $db = \frac{2}{4}(-16) = -8$.
- With $\eta=0.05$: $w_1 = 0.85, b_1 = 0.40$.

# 02 - Differential Calculus — Worked Examples

## Example 1: Chain Rule on $L(x) = (\sigma(2x) - 1)^2$ at $x = 0$
1. Forward: $z = 2(0) = 0$, $s = \sigma(0) = 0.5$, $L = (0.5 - 1)^2 = 0.25$.
2. Backward: $\frac{\partial L}{\partial s} = 2(s - 1) = -1.0$; $\frac{\partial s}{\partial z} = s(1-s) = 0.25$; $\frac{\partial z}{\partial x} = 2$.
3. Multiply: $\frac{dL}{dx} = (-1.0)(0.25)(2) = -0.5$.

## Example 2: Finite-Difference Step Size Trade-off
For $f(x) = \sin(x)$ at $x=1$: exact $f'(1) = \cos(1) \approx 0.540302305868$.
- Forward diff $(f(x+h)-f(x))/h$ has $O(h)$ error.
- Central diff $(f(x+h)-f(x-h))/(2h)$ cancels the $h^2 f''(x)$ term, giving $O(h^2)$ error—at $h=10^{-5}$, truncation error is $\sim 10^{-10}$.

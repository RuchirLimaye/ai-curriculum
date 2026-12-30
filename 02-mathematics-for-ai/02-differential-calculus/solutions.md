# 02 - Differential Calculus — Solutions

## Part A
1. $\sigma'(5) \approx 0.0066$; multiplying small derivatives across many layers shrinks gradients exponentially toward 0.
2. Central difference cancels the $O(h)$ second-derivative term, leaving $O(h^2)$ error.
3. $x + h$ rounds to $x$ because $h < \epsilon_{\text{mach}} \approx 2.22 \times 10^{-16}$, yielding `0.0`!

## Part B
1. $\frac{e^x}{1 + e^x} = \frac{1}{1 + e^{-x}} = \sigma(x)$ (derivative of Softplus is Sigmoid).
2. At $x=1$: $a = x+2 = 3$, $b = 3x = 3$, $y = ab = 9$. Backward: $\frac{\partial y}{\partial a} = 3, \frac{\partial y}{\partial b} = 3 \implies \frac{dy}{dx} = 3(1) + 3(3) = 12$.

## Part C
1. Calling `math.exp(-z)` for $z = -1000$ overflows; branching uses `exp(z)/(1+exp(z))` when $z < 0$ so the exponent is always $\le 0$.

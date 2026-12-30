# 02 - Differential Calculus — Notes

## 1. Problem Statement
Quantify how scalar outputs change with respect to scalar inputs and verify analytical gradients numerically.

## 2. Prerequisites
[01-linear-algebra](../01-linear-algebra/README.md)

## 3. Intuitive Explanation
The derivative $f'(x)$ is the best linear approximation to $f$ near $x$: $f(x+h) \approx f(x) + f'(x)h$. The chain rule propagates local sensitivities backward through composed functions.

## 4. Formal Definition
- **Derivative:** $f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}$.
- **Chain rule:** $\frac{d}{dx} f(g(x)) = f'(g(x)) \cdot g'(x)$.
- **Central finite difference:** $f'(x) \approx \frac{f(x+h) - f(x-h)}{2h}$ with $O(h^2)$ truncation error.

## 5. Mathematical Derivation
### Sigmoid Derivative
Let $\sigma(z) = (1 + e^{-z})^{-1}$. By the chain rule:
$$\sigma'(z) = -(1 + e^{-z})^{-2}(-e^{-z}) = \frac{1}{1+e^{-z}} \cdot \frac{e^{-z}}{1+e^{-z}} = \sigma(z)(1 - \sigma(z)).$$

### Central Difference Error
Taylor-expanding $f(x+h)$ and $f(x-h)$ around $x$:
$$f(x+h) - f(x-h) = 2h f'(x) + \frac{h^3}{3} f^{(3)}(x) + O(h^5) \implies \frac{f(x+h)-f(x-h)}{2h} = f'(x) + O(h^2).$$

### Detailed Mechanics
1. **Limits & Continuity:** $f$ is differentiable at $x$ if $\lim_{h\to 0}\frac{f(x+h)-f(x)}{h}$ exists. ReLU($z$) $= \max(0, z)$ has a kink at $z=0$ (subgradient $\in [0, 1]$, conventionally $0$ in PyTorch).
2. **Chain Rule & Computational Graphs:** Every scalar expression forms a DAG. Forward pass evaluates values; backward pass propagates $\frac{\partial L}{\partial u}$ from output to inputs.
3. **Taylor Expansion:** $f(x+h) = f(x) + f'(x)h + \frac{1}{2}f''(x)h^2 + O(h^3)$. Second-order Taylor approximation explains why curvature $f''(x)$ governs optimal step size in gradient descent.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
For $f(x) = \sigma(2x)$ at $x=0$: $g(0)=0, \sigma(0)=0.5$, $f'(0) = \sigma(0)(1-\sigma(0))\cdot 2 = 0.25 \cdot 2 = 0.5$.

## 7. Implementation
Runnable pure-Python implementations are in [code/fundamentals.py](code/fundamentals.py) and [code/implementation.py](code/implementation.py), with experiments in [code/experiments.py](code/experiments.py) and unit tests in [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Gradient checking of custom backward passes, activation function analysis (vanishing gradients when $\sigma'(z) \to 0$), Taylor approximations in second-order optimization.

## 9. Limitations & Failure Modes
Choosing $h$ too small ($10^{-15}$) causes floating-point cancellation; $h \approx 10^{-5}$ balances truncation and roundoff error.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Gilbert Strang, *Calculus*; 3Blue1Brown, *Essence of Calculus*.

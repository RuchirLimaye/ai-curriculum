# 06 - Optimization — Notes

## 1. Problem Statement
Minimize high-dimensional, potentially non-convex loss functions reliably and quickly.

## 2. Prerequisites
[03-multivariable-calculus](../03-multivariable-calculus/README.md)

## 3. Intuitive Explanation
Gradient descent steps downhill; Momentum accumulates velocity across consistent directions; Adam adapts per-parameter step sizes using first and second moments; AdamW decouples weight decay from adaptive scaling.

## 4. Formal Definition
- **Convexity:** $f(\lambda x + (1-\lambda)y) \le \lambda f(x) + (1-\lambda)f(y)$ for $\lambda \in [0,1]$.
- **GD:** $\theta_{t+1} = \theta_t - \eta \nabla f(\theta_t)$.
- **AdamW:** $m_t = \beta_1 m_{t-1} + (1-\beta_1)g_t$, $v_t = \beta_2 v_{t-1} + (1-\beta_2)g_t^2$, $\theta_{t+1} = (1 - \eta\lambda)\theta_t - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t}+\epsilon}$.

## 5. Mathematical Derivation
### Convergence of GD on $L$-smooth Convex Functions
If $\|\nabla f(x) - \nabla f(y)\| \le L\|x - y\|$, then $f(x - \eta \nabla f(x)) \le f(x) - \eta(1 - \frac{L\eta}{2})\|\nabla f(x)\|^2$. Choosing $\eta \le 1/L$ guarantees monotonic decrease.

### Detailed Mechanics
1. **Conditioning & Momentum:** In narrow valleys (high condition number $\kappa = L/\mu$), vanilla GD zig-zags across the steep axis. Momentum ($v_t = \beta v_{t-1} + g_t$) cancels oscillations and accelerates along the flat valley.
2. **Adam vs. AdamW:** Classic Adam couples L2 weight decay into the gradient $g_t$, which gets scaled down by $\sqrt{\hat{v}_t}$ for parameters with large gradients. AdamW decouples weight decay directly: $\theta_{t+1} = (1 - \eta\lambda)\theta_t - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t}+\epsilon}$.
3. **Constrained Optimization (KKT):** Minimizing $f(x)$ subject to $g(x) \le 0$ introduces Lagrange multiplier $\lambda \ge 0$ with complementary slackness $\lambda g(x^*) = 0$.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
Minimize $f(x) = (x - 3)^2$ from $x_0 = 0$ with $\eta = 0.2$: $g_0 = -6 \implies x_1 = 0 - 0.2(-6) = 1.2$; $g_1 = -3.6 \implies x_2 = 1.92$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Training neural networks & transformers (AdamW + cosine warmup), logistic/ridge regression, LoRA fine-tuning.

## 9. Limitations & Failure Modes
Learning rate $\eta > 2/L$ causes divergence; Adam without decoupled weight decay (Adam vs AdamW) degrades generalization.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Boyd & Vandenberghe, *Convex Optimization*; Loshchilov & Hutter (2019), *Decoupled Weight Decay Regularization*.

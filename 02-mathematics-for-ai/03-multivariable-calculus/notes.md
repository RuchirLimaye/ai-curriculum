# 03 - Multivariable Calculus — Notes

## 1. Problem Statement
Compute gradients, Jacobians, and Hessians for vector-valued functions and neural network layers.

## 2. Prerequisites
[02-differential-calculus](../02-differential-calculus/README.md), [01-linear-algebra](../01-linear-algebra/README.md)

## 3. Intuitive Explanation
The gradient $\nabla_x f(x)$ points in the direction of steepest ascent. For $f: \mathbb{R}^n \to \mathbb{R}^m$, the Jacobian $J \in \mathbb{R}^{m\times n}$ packages all first-order partial derivatives into a local linear map.

## 4. Formal Definition
- **Gradient:** $(\nabla_x f)_i = \frac{\partial f}{\partial x_i}$.
- **Jacobian:** $J_{ij} = \frac{\partial f_i}{\partial x_j}$ for $f: \mathbb{R}^n \to \mathbb{R}^m$.
- **Hessian:** $H_{ij} = \frac{\partial^2 f}{\partial x_i \partial x_j}$ (symmetric when $f \in C^2$).
- **Multivariable chain rule:** $\nabla_x (g \circ f)(x) = J_f(x)^\top \nabla_y g(y)$ (VJP).

## 5. Mathematical Derivation
### Gradient of Quadratic Form $f(x) = \frac{1}{2} x^\top A x - b^\top x$ (symmetric $A$)
For each coordinate $k$:
$$\frac{\partial}{\partial x_k} \left(\frac{1}{2} \sum_{i,j} A_{ij} x_i x_j\right) = \frac{1}{2} \sum_j A_{kj} x_j + \frac{1}{2} \sum_i A_{ik} x_i = (Ax)_k.$$
Thus $\nabla_x f(x) = Ax - b$, and the Hessian is $H = A$.

### Detailed Mechanics
1. **Directional Derivative:** Rate of change of $f$ along unit vector $u$ is $D_u f(x) = \nabla f(x)^\top u$, maximized when $u = \nabla f(x)/\|\nabla f(x)\|_2$.
2. **Vector-Jacobian Product (VJP):** Reverse-mode autodiff never materializes the full Jacobian $J \in \mathbb{R}^{m\times n}$ when $m=1$ (a scalar loss). Instead, each layer takes upstream $\bar{y} = \nabla_y L$ and computes $\bar{x} = J^\top \bar{y}$ directly.
3. **Matrix Linear Layer VJP:** For $Y = XW + b$ ($X: N\times d_{\text{in}}, W: d_{\text{in}}\times d_{\text{out}}$):
   - $\nabla_X L = (\nabla_Y L) W^\top$
   - $\nabla_W L = X^\top (\nabla_Y L)$
   - $\nabla_b L = \sum_{i=1}^N (\nabla_Y L)_{i,:}$

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
For $f(x_1, x_2) = x_1^2 + 3 x_1 x_2 + 2 x_2^2$ at $x=(1, 2)$: $\nabla f = [2x_1 + 3x_2, 3x_1 + 4x_2]^\top = [8, 11]^\top$, $H = \begin{pmatrix}2 & 3\\ 3 & 4\end{pmatrix}$.

## 7. Implementation
Runnable pure-Python implementations are in [code/fundamentals.py](code/fundamentals.py) and [code/implementation.py](code/implementation.py), with experiments in [code/experiments.py](code/experiments.py) and unit tests in [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Reverse-mode autodiff (VJP), Newton-Raphson second-order updates, Jacobian-vector products.

## 9. Limitations & Failure Modes
Materializing the full Hessian takes $O(d^2)$ memory, so deep learning uses first-order methods or Hessian-vector products.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Deisenroth et al., *Mathematics for Machine Learning* (Ch. 5); Parr & Howard, *The Matrix Calculus You Need For Deep Learning*.

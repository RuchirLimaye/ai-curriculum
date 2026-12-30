# 03 - Multivariable Calculus — Worksheet

## Part A: Concepts
1. Why does reverse-mode autodiff (VJP) dominate deep learning over forward-mode (JVP)?
2. What does an indefinite Hessian (both positive and negative eigenvalues) indicate at a critical point $\nabla f(x) = 0$?

## Part B: Hand Calculations
1. Compute $\nabla f(x)$ and $H(x)$ for $f(x_1, x_2) = x_1^3 + 2x_1 x_2 + x_2^2$ at $(1, 2)$.
2. Given $X \in \mathbb{R}^{32\times 128}$, $W \in \mathbb{R}^{128\times 64}$, what are the shapes of $dX, dW, db$?

## Part C: Coding
Verify `linear_vjp` in `code/implementation.py` against `numerical_gradient` in `code/fundamentals.py`.

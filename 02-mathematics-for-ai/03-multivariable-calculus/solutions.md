# 03 - Multivariable Calculus — Solutions

## Part A
1. Deep learning minimizes a scalar loss ($m=1$) w.r.t. millions of parameters ($n \gg 1$). Reverse-mode computes all $n$ partials in 1 backward pass; forward-mode would need $n$ passes.
2. A saddle point—common in high-dimensional neural network loss landscapes.

## Part B
1. $\nabla f = [3x_1^2 + 2x_2, 2x_1 + 2x_2]^\top = [7, 6]^\top$; $H = \begin{pmatrix}6x_1 & 2\\ 2 & 2\end{pmatrix} = \begin{pmatrix}6 & 2\\ 2 & 2\end{pmatrix}$.
2. $dX: (32, 128)$, $dW: (128, 64)$, $db: (64,)$.

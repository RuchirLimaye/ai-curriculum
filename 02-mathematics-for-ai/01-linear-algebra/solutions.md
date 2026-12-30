# 01 - Linear Algebra for AI — Solutions

## Part A: Concepts
1. Forming $A^\top A$ squares the condition number: $\kappa(A^\top A) = \kappa(A)^2$. Small floating-point perturbations get amplified; QR or SVD solves least squares with condition number $\kappa(A)$.
2. Eigendecomposition applies only to square matrices and uses one basis $Q$ ($A = Q\Lambda Q^{-1}$), which may not be orthogonal if $A$ is asymmetric. SVD applies to any $m\times n$ matrix using two orthogonal bases $U$ and $V$ ($A = U\Sigma V^\top$).
3. For $\|a\|_2 = \|b\|_2 = 1$, $\|a-b\|_2^2 = \|a\|_2^2 + \|b\|_2^2 - 2a^\top b = 2 - 2\cos(a,b)$.
4. $B \in \mathbb{R}^{d \times r}$ and $A \in \mathbb{R}^{r \times k}$ each have rank $\le r$, and $\operatorname{rank}(BA) \le \min(\operatorname{rank}(B), \operatorname{rank}(A)) \le r$.

## Part B: Hand Calculations
1. $\det(A - \lambda I) = (5-\lambda)(2-\lambda) - 4 = \lambda^2 - 7\lambda + 6 = (\lambda-6)(\lambda-1) = 0 \implies \lambda_1 = 6, \lambda_2 = 1$. Both $> 0$ and symmetric $\implies$ positive definite. Eigenvectors: $\frac{1}{\sqrt{5}}[2, 1]^\top$ and $\frac{1}{\sqrt{5}}[-1, 2]^\top$.
2. $\operatorname{proj}_u(v) = \frac{2+6}{1+1}[1,1]^\top = [4, 4]^\top$. Residual $r = [-2, 2]^\top$; $r^\top u = -2 + 2 = 0$.
3. $S = \frac{1}{2}\begin{pmatrix}2 & 4\\ 4 & 8\end{pmatrix} = \begin{pmatrix}1 & 2\\ 2 & 4\end{pmatrix}$.

## Part C: Coding & Debugging
1. The angle between a zero vector and any vector is mathematically undefined ($0/0$); returning `0.0` silently masks upstream zero-embedding bugs.
2. Duplicate features make $X$ rank-deficient, so $X^\top X$ has a zero eigenvalue and is non-invertible. Fix: drop collinear features, add Ridge regularization ($X^\top X + \lambda I$), or use `lstsq`/SVD.

## Part D: Design
$10^7 \times 1536 \times 4\text{ B} \approx 61.44\text{ GB}$. Reducing to $r=256$ cuts memory $6\times$ to $\sim 10.24\text{ GB}$ and speeds up dot products $6\times$, at the cost of losing variance in the discarded $1280$ dimensions (measure Recall@k before/after).

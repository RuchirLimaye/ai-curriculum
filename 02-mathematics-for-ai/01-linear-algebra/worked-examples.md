# 01 - Linear Algebra for AI — Worked Examples

## Example 1: Cosine Similarity vs. L2 Distance on Unit Vectors
Let $u = [0.6, 0.8]^\top$ and $v = [0.8, 0.6]^\top$.
1. Norms: $\|u\|_2 = \sqrt{0.36 + 0.64} = 1.0$, $\|v\|_2 = 1.0$.
2. Dot product: $u^\top v = 0.6(0.8) + 0.8(0.6) = 0.96$.
3. Squared L2 distance: $\|u - v\|_2^2 = (-0.2)^2 + (0.2)^2 = 0.08$.
4. Identity check: $2(1 - u^\top v) = 2(1 - 0.96) = 0.08$. Ranking unit embeddings by cosine similarity is identical to ranking by negative L2 distance.

## Example 2: 2x2 Eigendecomposition & Positive Definiteness
Let $A = \begin{pmatrix} 3 & 1 \\ 1 & 3 \end{pmatrix}$.
1. Characteristic equation: $\det(A - \lambda I) = (3 - \lambda)^2 - 1 = \lambda^2 - 6\lambda + 8 = (\lambda - 4)(\lambda - 2) = 0$.
2. Eigenvalues: $\lambda_1 = 4, \lambda_2 = 2$. Since both $\lambda_i > 0$ and $A = A^\top$, $A$ is **positive definite**.
3. Eigenvectors: For $\lambda_1 = 4$, $(A - 4I)v = \begin{pmatrix}-1 & 1\\ 1 & -1\end{pmatrix}v = 0 \implies v_1 = \frac{1}{\sqrt{2}}[1, 1]^\top$. For $\lambda_2 = 2$, $v_2 = \frac{1}{\sqrt{2}}[1, -1]^\top$.

## Example 3: Orthogonal Projection onto a Line
Project $v = [3, 4]^\top$ onto $u = [1, 0]^\top$:
$$\operatorname{proj}_u(v) = \frac{v^\top u}{u^\top u} u = \frac{3}{1}[1, 0]^\top = [3, 0]^\top.$$
Residual $r = v - \operatorname{proj}_u(v) = [0, 4]^\top$, and $r^\top u = 0$ (orthogonal).

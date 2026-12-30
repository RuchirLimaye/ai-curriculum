# 01 - Linear Algebra for AI — Notes

## 1. Problem Statement
Represent high-dimensional data (embeddings, images, weights) and compute transformations, projections, and low-rank approximations efficiently and stably.

## 2. Prerequisites
[01-foundations/04-python-programming](../../01-foundations/04-python-programming/notes.md)

## 3. Intuitive Explanation
A matrix $A \in \mathbb{R}^{m \times n}$ is a linear map that stretches, rotates, reflects, or projects $\mathbb{R}^n$ into $\mathbb{R}^m$. Eigenvalues measure stretching along invariant directions; SVD generalizes this to any rectangular matrix via orthogonal rotations and non-negative scaling.

## 4. Formal Definition
- **Vector space & basis:** A set $V$ closed under addition and scalar multiplication. A basis is a linearly independent spanning set; its size is $\dim(V)$.
- **Rank:** $\operatorname{rank}(A) = \dim(\operatorname{col}(A)) = \dim(\operatorname{row}(A)) \le \min(m, n)$.
- **Norms & inner product:** $\langle x, y \rangle = x^\top y$, $\|x\|_2 = \sqrt{x^\top x}$, $\|x\|_1 = \sum_i |x_i|$.
- **Eigenvalue equation:** $A v = \lambda v$ for square $A \in \mathbb{R}^{n \times n}$, $v \neq 0$.
- **SVD:** $A = U \Sigma V^\top$ where $U \in \mathbb{R}^{m\times m}, V \in \mathbb{R}^{n\times n}$ are orthogonal and $\Sigma$ has singular values $\sigma_1 \ge \sigma_2 \ge \dots \ge 0$.
- **Positive definite (PD):** Symmetric $A$ with $x^\top A x > 0$ for all $x \neq 0$ (all eigenvalues $\lambda_i > 0$).

## 5. Mathematical Derivation
### Projection onto a subspace & Normal Equations
To project $b \in \mathbb{R}^m$ onto $\operatorname{col}(A)$ where $A \in \mathbb{R}^{m\times n}$ has full column rank, the residual $r = b - A\hat{x}$ must be orthogonal to every column of $A$:
$$A^\top (b - A\hat{x}) = 0 \implies A^\top A \hat{x} = A^\top b \implies \hat{x} = (A^\top A)^{-1} A^\top b.$$

### PCA via Covariance Eigendecomposition / SVD
Given centered data $X_c \in \mathbb{R}^{N\times d}$ with SVD $X_c = U\Sigma V^\top$, the sample covariance is:
$$S = \frac{1}{N-1} X_c^\top X_c = \frac{1}{N-1} V \Sigma^2 V^\top.$$
Thus the right singular vectors $V$ are the principal directions, and the variance along direction $v_k$ is $\sigma_k^2 / (N-1)$.

### Symbol Table & Dimensions
| Symbol | Meaning | Shape |
|---|---|---|
| $x, y$ | Column vectors (features, embeddings) | $\mathbb{R}^d$ |
| $A$ | Linear transformation / data matrix | $\mathbb{R}^{m \times n}$ |
| $U, V$ | Orthogonal matrices ($U^\top U = I_m$, $V^\top V = I_n$) | $\mathbb{R}^{m \times m}, \mathbb{R}^{n \times n}$ |
| $\Sigma$ | Diagonal matrix of singular values $\sigma_1 \ge \dots \ge 0$ | $\mathbb{R}^{m \times n}$ |

### Detailed Mechanics
1. **Vector Spaces, Basis & Rank:** A basis is a minimal spanning set of linearly independent vectors. $\operatorname{rank}(A)$ equals the number of linearly independent columns (or rows) and equals the number of nonzero singular values. By the Rank-Nullity Theorem, $\operatorname{rank}(A) + \dim(\ker(A)) = n$.
2. **Orthogonal Projections:** Projecting $b$ onto unit vector $u$ gives $(u^\top b)u$. Projecting onto $\operatorname{col}(A)$ gives $\hat{b} = A(A^\top A)^{-1}A^\top b$; the projection matrix $P = A(A^\top A)^{-1}A^\top$ is symmetric ($P^\top = P$) and idempotent ($P^2 = P$).
3. **Eigendecomposition vs. SVD:** Only square matrices can have eigendecompositions $A = Q\Lambda Q^{-1}$ (symmetric real matrices always have orthogonal $Q$ and real $\Lambda$ by the Spectral Theorem). *Every* real matrix $A \in \mathbb{R}^{m\times n}$ has an SVD $A = U\Sigma V^\top$. Truncating to top $r$ singular values gives the optimal rank-$r$ Frobenius/spectral approximation (Eckart–Young–Mirsky theorem).
4. **Positive Definite Matrices:** Symmetric $A$ is positive definite ($A \succ 0$) iff $x^\top A x > 0\ \forall x \neq 0$ iff all $\lambda_i > 0$ iff all leading principal minors $> 0$. In optimization, $H(x^*) \succ 0$ certifies a strict local minimum.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
1. **Cosine similarity & L2 equivalence:** For unit vectors $u=[0.6, 0.8]^\top, v=[0.8, 0.6]^\top$: $u^\top v = 0.48 + 0.48 = 0.96$, while $\|u-v\|_2^2 = (-0.2)^2 + (0.2)^2 = 0.08 = 2(1 - 0.96)$.
2. **2x2 Eigenvalues:** $A = \begin{pmatrix}3 & 1\\ 1 & 3\end{pmatrix}$. Characteristic polynomial $(\lambda-3)^2 - 1 = 0 \implies \lambda_1=4, \lambda_2=2$, eigenvectors $[1,1]^\top/\sqrt{2}$ and $[1,-1]^\top/\sqrt{2}$. Both $\lambda > 0 \implies A$ is positive definite.

## 7. Implementation
Runnable pure-Python implementations are in [code/fundamentals.py](code/fundamentals.py) and [code/implementation.py](code/implementation.py), with experiments in [code/experiments.py](code/experiments.py) and unit tests in [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Embeddings & cosine retrieval, LoRA low-rank updates ($\Delta W = BA$), PCA compression, whitening, Hessian curvature analysis (PD = local minimum).

## 9. Limitations & Failure Modes
Naive $(A^\top A)^{-1}$ squares the condition number $\kappa(A)^2$; use QR or SVD for ill-conditioned systems. High-dimensional vectors suffer from distance concentration.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Gilbert Strang, *Introduction to Linear Algebra*; Deisenroth et al., *Mathematics for Machine Learning* (Ch. 2–4).

# 01 - Linear Algebra for AI — Cheatsheet

- **Dot product:** $a^\top b = \sum_i a_i b_i = \|a\|_2 \|b\|_2 \cos\theta$
- **Unit-vector L2 / Cosine:** $\|a - b\|_2^2 = 2(1 - \cos(a, b))$
- **Matrix multiply shapes:** $(m \times k)(k \times n) \to (m \times n)$; $(AB)^\top = B^\top A^\top$
- **Rank-Nullity:** $\operatorname{rank}(A) + \dim(\ker A) = n$
- **Normal Equations:** $\hat{x} = (A^\top A)^{-1} A^\top b$ (prefer QR/SVD in code)
- **SVD:** $A = U\Sigma V^\top$; rank-$r$ best approximation keeps top $r$ singular values
- **PCA:** Right singular vectors of centered $X_c$ = eigenvectors of covariance $\frac{1}{N-1}X_c^\top X_c$
- **Positive Definite ($A \succ 0$):** Symmetric, $\lambda_i > 0\ \forall i$, $x^\top A x > 0\ \forall x \neq 0$

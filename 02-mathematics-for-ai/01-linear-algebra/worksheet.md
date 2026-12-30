# 01 - Linear Algebra for AI — Worksheet

Attempt all sections before checking [solutions.md](solutions.md).

## Part A: Concepts
1. Why does $(A^\top A)^{-1} A^\top b$ fail numerically when columns of $A$ are nearly collinear?
2. What is the geometric difference between eigendecomposition and SVD?
3. Why is cosine similarity equivalent to negative Euclidean distance for L2-normalized embeddings?
4. In LoRA ($W' = W + BA$), why is $\operatorname{rank}(BA) \le r$?

## Part B: Hand Calculations
1. Compute the eigenvalues and normalized eigenvectors of $A = \begin{pmatrix} 5 & 2 \\ 2 & 2 \end{pmatrix}$. Is $A$ positive definite?
2. Project $v = [2, 6]^\top$ onto $u = [1, 1]^\top$ and verify the residual is orthogonal to $u$.
3. Given $X_c = \begin{pmatrix}-1 & -2\\ 0 & 0\\ 1 & 2\end{pmatrix}$, compute the sample covariance matrix $S = \frac{1}{N-1} X_c^\top X_c$.

## Part C: Coding & Debugging
1. In `code/fundamentals.py`, why does `cosine_similarity([0, 0], [1, 0])` raise `ValueError` instead of returning `0.0`?
2. A colleague computes `np.linalg.inv(X.T @ X) @ X.T @ y` on a dataset with duplicate features and gets `LinAlgError: Singular matrix`. Explain the cause and the fix.

## Part D: Design
You are storing 10M 1536-dim float32 embeddings. How much memory does the raw matrix take, and how does PCA/SVD truncation to $r=256$ change memory and retrieval trade-offs?

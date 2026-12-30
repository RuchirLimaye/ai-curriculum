# Mini-Project — Pure-Python PCA & Rank-1 Matrix Approximator

Build a standalone script using `code/fundamentals.py` and `code/implementation.py` that:
1. Centers a synthetic 2D dataset with correlated features.
2. Computes its $2\times 2$ covariance matrix $S$.
3. Extracts the principal direction $v_1$ via `power_iteration(S)`.
4. Projects all points onto $v_1$ and reports the fraction of variance retained ($\lambda_1 / \operatorname{tr}(S)$).

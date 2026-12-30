# Lab 01 — Linear Algebra: Power Iteration, Spectral Gap & Subspace Projection

## Objectives
1. Compute orthogonal projections and verify residual orthogonality ($r^\top u = 0$).
2. Measure how spectral gap $|\lambda_1 / \lambda_2|$ controls `power_iteration` convergence speed.
3. Verify positive definiteness of $2\times 2$ covariance matrices.

## Steps
1. Run `python3 -m unittest discover -s tests` to verify all invariants (including NaN/Inf and non-rectangular matrix rejection).
2. Run `python3 -m code.experiments` and record `dominant_eigenvalue` for $A = [[4, 1], [1, 3]]$.
3. Hand calculation check: compute $\lambda_1, \lambda_2$ of $A = [[4, 1], [1, 3]]$ by solving $(4-\lambda)(3-\lambda)-1 = 0$ and confirm `power_iteration` matches $\frac{7+\sqrt{5}}{2} \approx 4.618034$.

# 06 - Dimensionality Reduction — Notes

## 1. Problem Statement
Compress high-dimensional features while preserving variance (PCA) or local neighborhood structure (t-SNE, UMAP).

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
PCA projects data onto orthogonal directions of maximum variance; t-SNE and UMAP preserve local neighbor probabilities for 2D/3D visualization (non-linear).

## 4. Formal Definition
PCA: $\max_{\|w\|=1} w^\top S w$ where $S$ is the sample covariance matrix.

## 5. Mathematical Derivation
By Lagrange multipliers on $w^\top S w - \lambda(w^\top w - 1)$, $Sw = \lambda w$ — the top eigenvector maximizes projected variance.

### Detailed Mechanics
1. **PCA vs. t-SNE/UMAP:** PCA is linear, global, deterministic, and supports out-of-sample `.transform(X_new)`. t-SNE and UMAP are non-linear, stochastic, preserve local neighborhoods for 2D visualization, and should **not** be used as distance-preserving downstream features without care.

## 6. Worked Examples
Correlated points $[(1,1),(2,2),(3,3)]$ have 100% variance along $[1/\sqrt{2}, 1/\sqrt{2}]$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Compare from-scratch pure-Python/NumPy behavior with `scikit-learn` baselines before deploying.

## 9. Limitations & Failure Modes
Watch for data leakage, unscaled features, class imbalance, and distribution shift.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Hastie, Tibshirani, Friedman, *The Elements of Statistical Learning*; Bishop, *PRML*.

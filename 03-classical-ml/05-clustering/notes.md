# 05 - Clustering — Notes

## 1. Problem Statement
Discover structure in unlabeled data with K-Means, Hierarchical Clustering, and DBSCAN.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
K-Means alternates assigning points to nearest centroids and updating centroids to cluster means. DBSCAN groups dense regions and marks sparse points as noise.

## 4. Formal Definition
K-Means objective (inertia): $\min_{C, \mu} \sum_{k=1}^K \sum_{x_i \in C_k} \|x_i - \mu_k\|_2^2$.

## 5. Mathematical Derivation
Each Lloyd step (assignment + centroid mean update) monotonically decreases inertia because the mean minimizes sum of squared distances.

### Detailed Mechanics
1. **K-Means Assumptions:** Assumes spherical, equal-variance clusters and requires specifying $K$ upfront. Sensitive to initialization (use K-Means++).
2. **DBSCAN:** Density-based (`eps`, `min_samples`). Discovers arbitrary non-convex shapes and labels outliers as `-1` without needing $K$, but struggles with varying-density clusters.

## 6. Worked Examples
Two tight clusters around $(0,0)$ and $(10,10)$ converge in 1–2 iterations.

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

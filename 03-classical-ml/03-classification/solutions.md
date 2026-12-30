# 03 - Classification — Solutions

## Part A
1. Euclidean distance is dominated by the feature with the largest numeric scale (income), effectively ignoring age.
2. Without regularization, $\|w\| \to \infty$ drives $\sigma(w^\top x) \to 0/1$ to push log-loss toward zero.

# 03 - Classification — Cheatsheet

- **Logistic Loss:** $-[y\log p + (1-y)\log(1-p)]$, gradient $\frac{1}{n}X^\top(\sigma(Xw)-y)$
- **KNN:** Non-parametric, $O(Nd)$ query time, requires feature scaling
- **SVM:** Max-margin, hinge loss, kernel trick for non-linear boundaries

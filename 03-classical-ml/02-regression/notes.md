# 02 - Regression — Notes

## 1. Problem Statement
Predict continuous targets using linear, polynomial, Ridge, and Lasso regression.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Linear regression fits $\hat{y} = w^\top x + b$. Ridge adds $\lambda \|w\|_2^2$ to shrink correlated weights; Lasso adds $\lambda \|w\|_1$ to induce sparsity.

## 4. Formal Definition
Ridge objective: $L(w) = \frac{1}{n}\|Xw - y\|_2^2 + \lambda \|w\|_2^2$; closed form $\hat{w} = (X^\top X + n\lambda I)^{-1} X^\top y$.

## 5. Mathematical Derivation
$\nabla_w L(w) = \frac{2}{n} X^\top (Xw - y) + 2\lambda w = 0 \implies (X^\top X + n\lambda I)w = X^\top y$.

### Detailed Mechanics
1. **Ridge (L2) vs. Lasso (L1):** Ridge shrinks correlated coefficients smoothly toward zero and makes $(X^\top X + \lambda I)$ strictly positive definite (always invertible). Lasso's $|w_j|$ corner at $0$ drives irrelevant weights to *exact* zero (automatic feature selection).
2. **Closed-Form vs. Gradient Descent:** Normal equations take $O(nd^2 + d^3)$ time—fast for $d < 10^4$, infeasible for $d = 10^6$. Mini-batch SGD scales linearly in $d$.

## 6. Worked Examples
Fitting $y = 2x + 1$ with 1D GD: $w$ converges to $2.0$, $b$ to $1.0$.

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

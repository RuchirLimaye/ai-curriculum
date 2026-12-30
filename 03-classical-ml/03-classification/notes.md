# 03 - Classification — Notes

## 1. Problem Statement
Predict discrete class probabilities and decision boundaries with Logistic Regression, Naive Bayes, KNN, and SVM.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Logistic regression models log-odds linearly; KNN classifies by local neighborhood votes; SVM maximizes the margin between classes.

## 4. Formal Definition
Logistic loss: $\ell(w) = -\frac{1}{n}\sum_i [y_i \log \sigma(w^\top x_i) + (1-y_i)\log(1-\sigma(w^\top x_i))]$.

## 5. Mathematical Derivation
Gradient of binary cross-entropy w.r.t. $w$: $\nabla_w \ell = \frac{1}{n} X^\top (\sigma(Xw) - y)$.

### Detailed Mechanics
1. **Logistic Regression vs. SVM:** Logistic regression minimizes smooth log-loss and outputs calibrated probabilities. Linear SVM minimizes hinge loss $\max(0, 1 - y_i(w^\top x_i + b))$ and depends only on support vectors near the margin.
2. **KNN Curse of Dimensionality:** In high dimensions, distances to nearest and farthest neighbors converge, degrading KNN unless features are scaled and low-dimensional.

## 6. Worked Examples
For linearly separable 1D points $x=[-2,-1,1,2], y=[0,0,1,1]$, logistic regression learns $w > 0, b \approx 0$.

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

# 08 - Feature Engineering — Notes

## 1. Problem Statement
Transform raw inputs into leak-free, well-scaled features for linear, distance, and tree models.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Fit scalers/imputers ONLY on the training split and apply the learned statistics to validation/test to prevent data leakage.

## 4. Formal Definition
Standardization: $z = (x - \mu_{\text{train}}) / \sigma_{\text{train}}$.

## 5. Mathematical Derivation
Fitting $\mu, \sigma$ on train+test leaks test distribution moments into training.

### Detailed Mechanics
1. **Fit-Transform Separation:** `fit()` computes parameters (mean, std, vocabulary, target-encoding stats) strictly on `X_train`; `transform()` applies those frozen parameters to `X_val` and `X_test`.
2. **Missingness as Signal:** Often *why* a value is missing is predictive—add a binary `is_missing` indicator before imputing.

## 6. Worked Examples
Train $[0, 2]$ gives $\mu=1, \sigma=1$; test $[4]$ transforms to $3.0$.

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

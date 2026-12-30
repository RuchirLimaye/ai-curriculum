# 01 - ML Fundamentals — Notes

## 1. Problem Statement
Formalize Empirical Risk Minimization (ERM) and prevent evaluation leakage via strict split discipline.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
A learning algorithm searches a hypothesis space $\mathcal{H}$ to minimize expected risk $R(h) = \mathbb{E}[\ell(h(x), y)]$ using finite empirical risk $\hat{R}(h) = \frac{1}{n}\sum_i \ell(h(x_i), y_i)$.

## 4. Formal Definition
ERM: $\hat{h} = \arg\min_{h \in \mathcal{H}} \frac{1}{n} \sum_{i=1}^n \ell(h(x_i), y_i) + \lambda \Omega(h)$.

## 5. Mathematical Derivation
Splitting data into train/val/test ensures $\hat{R}_{\text{test}}(\hat{h})$ is an unbiased estimator of $R(\hat{h})$ only if the test set is touched once.

### Detailed Mechanics
1. **Inductive Bias:** Every model makes assumptions about the target function (linear separability, local smoothness, axis-aligned splits). Without inductive bias, generalization beyond seen examples is impossible (No Free Lunch theorem).
2. **Data Leakage Taxonomy:** (a) Target leakage (features derived from future/outcome), (b) Preprocessing leakage (fitting scalers/imputers on full dataset), (c) Group/temporal leakage (same entity or future timestamp in train and test).
3. **Baseline-First Discipline:** Always measure a trivial baseline (majority class, mean predictor, or linear model) before training complex ensembles or neural networks.

## 6. Worked Examples
If baseline majority-class accuracy is 95%, a 94% model is worse than trivial.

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

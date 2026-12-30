# 09 - Model Selection — Notes

## 1. Problem Statement
Select models and hyperparameters without overfitting the validation set or leaking grouped/temporal data.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Use Stratified K-Fold for imbalanced classification, Group K-Fold when samples share entities (patients/documents), and TimeSeriesSplit for temporal data.

## 4. Formal Definition
K-fold CV estimate: $\text{CV}_K = \frac{1}{K} \sum_{k=1}^K L_{\text{val}}^{(k)}$.

## 5. Mathematical Derivation
Nested CV separates hyperparameter selection (inner loop) from unbiased generalization estimation (outer loop).

### Detailed Mechanics
1. **CV Strategy Selection:** Standard K-Fold (i.i.d. regression), Stratified K-Fold (imbalanced classification), Group K-Fold (multiple samples per user/document/video), TimeSeriesSplit (temporal ordering).
2. **Nested CV:** Inner CV selects hyperparameters; outer CV estimates unbiased generalization performance.

## 6. Worked Examples
5-fold CV on 10 items yields 5 folds of 2 validation items each.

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

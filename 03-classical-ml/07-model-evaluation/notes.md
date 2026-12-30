# 07 - Model Evaluation — Notes

## 1. Problem Statement
Measure ranking, imbalanced classification, and probability calibration honestly.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Accuracy fails under class imbalance. ROC-AUC measures ranking across thresholds; PR-AUC focuses on the positive class; Brier score measures probability calibration.

## 4. Formal Definition
Brier score: $\text{BS} = \frac{1}{n} \sum_{i=1}^n (p_i - y_i)^2$.

## 5. Mathematical Derivation
ROC-AUC equals $P(\hat{s}(x^+) > \hat{s}(x^-))$, the probability a random positive ranks above a random negative.

### Detailed Mechanics
1. **ROC-AUC vs. PR-AUC:** ROC-AUC uses False Positive Rate ($\text{FP}/(\text{FP}+\text{TN})$), which stays tiny when negatives vastly outnumber positives. PR-AUC uses Precision ($\text{TP}/(\text{TP}+\text{FP})$), making it far more informative on rare-event datasets (fraud, defects).
2. **Calibration:** A model predicting $p=0.8$ is calibrated if 80% of such predictions are positive. Brier score decomposes into calibration + refinement.

## 6. Worked Examples
Perfect separation yields ROC-AUC = 1.0; random guessing yields 0.5.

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

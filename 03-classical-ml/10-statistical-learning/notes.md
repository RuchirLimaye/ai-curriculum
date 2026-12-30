# 10 - Statistical Learning — Notes

## 1. Problem Statement
Understand generalization gaps, model capacity, bias-variance trade-off, and modern double descent.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
With probability $\ge 1-\delta$, $|R(h) - \hat{R}(h)| \le \sqrt{\frac{\ln|\mathcal{H}| + \ln(2/\delta)}{2n}}$ for finite hypothesis classes.

## 4. Formal Definition
Hoeffding + Union Bound: $P(\exists h \in \mathcal{H}: |R(h)-\hat{R}(h)| > \epsilon) \le 2|\mathcal{H}|e^{-2n\epsilon^2}$.

## 5. Mathematical Derivation
Setting $2|\mathcal{H}|e^{-2n\epsilon^2} = \delta$ and solving for $\epsilon$ gives the finite-class generalization bound.

### Detailed Mechanics
1. **Sample Complexity:** From Hoeffding + Union Bound, to guarantee generalization error $\le \epsilon$ with probability $\ge 1-\delta$, we need $n \ge \frac{\ln|\mathcal{H}| + \ln(2/\delta)}{2\epsilon^2}$ samples—growing only logarithmically in $|\mathcal{H}|$.
2. **Double Descent:** Classical U-shaped bias-variance curves occur up to the interpolation threshold ($p \approx n$). Beyond it ($p \gg n$), minimum-norm/implicit-regularization solutions often improve again!

## 6. Worked Examples
For $|\mathcal{H}|=100, \delta=0.05, n=1000$, $\epsilon \approx 0.064$.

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

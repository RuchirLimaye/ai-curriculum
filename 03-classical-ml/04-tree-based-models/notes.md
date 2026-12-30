# 04 - Tree-Based Models — Notes

## 1. Problem Statement
Partition feature space non-linearly with Decision Trees, Random Forests, and Gradient Boosted Trees.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
A decision tree greedily splits on the feature/threshold maximizing impurity reduction (Gini or Entropy). Random Forests average decorrelated trees (reducing variance); Gradient Boosting fits sequential trees to negative gradients/residuals (reducing bias).

## 4. Formal Definition
Gini impurity: $G(p) = 1 - \sum_k p_k^2$. Split gain: $\Delta G = G(\text{parent}) - \frac{n_L}{n}G(L) - \frac{n_R}{n}G(R)$.

## 5. Mathematical Derivation
In GBDT with squared error $\frac{1}{2}(y - F(x))^2$, the negative gradient is $-\frac{\partial \ell}{\partial F} = y - F(x)$ (the residual).

### Detailed Mechanics
1. **Why Trees Need No Feature Scaling:** Splits depend only on threshold orderings $x_j \le t$, which are invariant to monotonic transformations.
2. **Bagging (Random Forest) vs. Boosting (GBDT/XGBoost):** Random Forest trains deep, low-bias/high-variance trees in parallel on bootstrap samples + random feature subsets and averages them to cut variance. GBDT trains shallow, high-bias trees sequentially on pseudo-residuals $-\nabla_F \ell(y, F(x))$ to cut bias.

## 6. Worked Examples
Pure node $p=[1,0]$ has $G=0$; 50/50 node has $G=0.5$.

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

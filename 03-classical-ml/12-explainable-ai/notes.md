# 12 - Explainable AI & Model Interpretability — Notes

## 1. Problem Statement
Attribute model predictions to input features/pixels and diagnose spurious shortcuts without misinterpreting correlated features.

## 2. Prerequisites
[03-classification](../03-classification/README.md), [04-tree-based-models](../04-tree-based-models/README.md)

## 3. Intuitive Explanation
Permutation importance measures drop in validation score when a feature is shuffled. SHAP computes exact/approximated Shapley values—the unique additive attribution satisfying efficiency, symmetry, dummy, and additivity. Grad-CAM highlights spatial CNN regions with positive class-gradient weight.

## 4. Formal Definition
- **Shapley Value:** $\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(|N|-|S|-1)!}{|N|!}[v(S\cup\{i\}) - v(S)]$.
- **Efficiency:** $\sum_{i=1}^d \phi_i = f(x) - \mathbb{E}[f(X)]$.

## 5. Mathematical Derivation
### Linear Model Exact Shapley Values
For $f(x) = b + \sum_{i=1}^d w_i x_i$ with independent features, the marginal contribution of adding feature $i$ to any coalition $S$ is identically $w_i(x_i - \mathbb{E}[X_i])$, so $\phi_i(x) = w_i(x_i - \mathbb{E}[X_i])$.

## 6. Worked Examples
Linear model $f(x) = 2x_1 - 3x_2$ with $\mathbb{E}[X] = [1, 1]$ at $x = [3, 0]$: $\phi_1 = 2(3-1) = +4$, $\phi_2 = -3(0-1) = +3$; sum $= +7 = f(3,0) - f(1,1) = 6 - (-1)$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Model debugging (catching watermark/hospital-tag shortcuts via Grad-CAM), regulated credit/medical explanations, error attribution.

## 9. Limitations & Failure Modes
Permutation importance and marginal SHAP extrapolate into unrealistic feature combinations when features are strongly correlated; saliency maps can be insensitive to model randomization.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Lundberg & Lee (2017), *A Unified Approach to Interpreting Model Predictions (SHAP)*; Selvaraju et al. (2017), *Grad-CAM*.

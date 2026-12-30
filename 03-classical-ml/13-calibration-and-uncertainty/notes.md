# 13 - Model Calibration & Uncertainty Quantification — Notes

## 1. Problem Statement
Ensure predicted probabilities reflect true empirical frequencies and abstain safely when uncertainty is high.

## 2. Prerequisites
[07-model-evaluation](../07-model-evaluation/README.md), [02-mathematics-for-ai/05-statistical-inference](../../02-mathematics-for-ai/05-statistical-inference/README.md)

## 3. Intuitive Explanation
A modern neural network can be 95% accurate yet overconfident (predicting 0.99 on wrong answers). Expected Calibration Error (ECE) measures binned confidence-accuracy gaps; Temperature Scaling rescales logits on validation data; Conformal Prediction provides distribution-free coverage guarantees.

## 4. Formal Definition
- **ECE:** $\sum_{m=1}^M \frac{|B_m|}{n} |\operatorname{acc}(B_m) - \operatorname{conf}(B_m)|$.
- **Conformal Prediction (Split):** Output prediction set $C(x) = \{y : s(x, y) \le \hat{q}_{1-\alpha}\}$ guaranteeing $P(Y_{\text{new}} \in C(X_{\text{new}})) \ge 1 - \alpha$ under exchangeability.

## 5. Mathematical Derivation
### Temperature Scaling Preserves Top-1 Accuracy
For $p_i(T) = \frac{\exp(z_i / T)}{\sum_j \exp(z_j / T)}$ with $T > 0$, dividing by $T$ is strictly monotonic, so $\arg\max_i p_i(T) = \arg\max_i z_i$ never changes while NLL/ECE improve.

## 6. Worked Examples
10 predictions with confidence `0.9` and 7 correct -> $\operatorname{conf}=0.9, \operatorname{acc}=0.7 \implies \text{ECE} = 0.20$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Medical/autonomous selective abstention (route low-confidence predictions to human review), conformal prediction intervals, RAG hallucination abstention.

## 9. Limitations & Failure Modes
Conformal coverage guarantees break under covariate/distribution shift; Platt scaling assumes a logistic calibration curve.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Guo et al. (2017), *On Calibration of Modern Neural Networks*; Angelopoulos & Bates (2023), *Conformal Prediction: A Gentle Introduction*.

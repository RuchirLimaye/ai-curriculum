# 02 - Causal Inference (Optional Specialization) — Notes

## 1. Problem Statement
Distinguish correlation from causal effect $P(Y \mid do(T=1))$ when randomized experiments are unavailable.

## 2. Prerequisites
[02-mathematics-for-ai/05-statistical-inference](../../02-mathematics-for-ai/05-statistical-inference/README.md)

## 3. Intuitive Explanation
Confounders $Z$ influence both treatment $T$ and outcome $Y$, creating spurious correlation. Conditioning on a valid backdoor adjustment set $Z$ blocks non-causal paths; Inverse Probability Weighting (IPW) reweights samples by propensity $e(x) = P(T=1\mid X=x)$.

## 4. Formal Definition
- **ATE:** $\mathbb{E}[Y(1) - Y(0)]$.
- **IPW Estimator:** $\frac{1}{n}\sum_i \left(\frac{T_i Y_i}{e(X_i)} - \frac{(1-T_i) Y_i}{1 - e(X_i)}\right)$.

## 5. Mathematical Derivation
Conditioning on a **collider** ($T \to C \leftarrow Y$) opens a spurious path (selection bias)—never control for colliders or post-treatment descendants!

## 6. Worked Examples
With $T=[1, 0], Y=[10, 4], e=[0.5, 0.5]$: $\text{ATE}_{\text{IPW}} = \frac{1}{2}(20 - 8) = 6.0$.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Observational A/B analysis, uplift modeling, healthcare & policy impact estimation.

## 9. Limitations & Failure Modes
Unobserved confounding violates ignorability; extreme propensities ($e \approx 0$ or $1$) explode IPW variance.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Pearl, *Causality*; Hernán & Robins, *Causal Inference: What If*.

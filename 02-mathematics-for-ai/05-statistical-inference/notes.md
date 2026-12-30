# 05 - Statistical Inference — Notes

## 1. Problem Statement
Estimate unknown model parameters from finite noisy samples and quantify confidence in model comparisons and A/B tests.

## 2. Prerequisites
[04-probability-theory](../04-probability-theory/README.md)

## 3. Intuitive Explanation
MLE finds parameters that make observed data most probable; MAP adds a prior belief (which acts as regularization). Confidence intervals and hypothesis tests prevent mistaking sampling noise for real model improvements.

## 4. Formal Definition
- **MLE:** $\hat{\theta}_{\text{MLE}} = \arg\max_\theta \sum_{i=1}^n \log p(x_i \mid \theta)$.
- **MAP:** $\hat{\theta}_{\text{MAP}} = \arg\max_\theta \left[\sum_{i=1}^n \log p(x_i \mid \theta) + \log p(\theta)\right]$.
- **Standard Error & 95% CI:** $\text{SE} = s / \sqrt{n}$, $\text{CI}_{95\%} \approx \bar{x} \pm 1.96 \cdot \text{SE}$.
- **Bias-Variance Decomposition:** $\mathbb{E}[(y - \hat{f}(x))^2] = \operatorname{Bias}(\hat{f}(x))^2 + \operatorname{Var}(\hat{f}(x)) + \sigma^2_\epsilon$.

## 5. Mathematical Derivation
### Gaussian MLE = Sample Mean & Variance
For $x_1,\dots,x_n \sim \mathcal{N}(\mu, \sigma^2)$, the log-likelihood is $\ell(\mu,\sigma^2) = -\frac{n}{2}\log(2\pi\sigma^2) - \frac{1}{2\sigma^2}\sum_i (x_i - \mu)^2$. Setting $\frac{\partial \ell}{\partial \mu} = 0$ yields $\hat{\mu}_{\text{MLE}} = \frac{1}{n}\sum_i x_i$.

### MAP with Gaussian Prior = L2 Regularization
With prior $\theta \sim \mathcal{N}(0, \tau^2 I)$, $-\log p(\theta) = \frac{\|\theta\|_2^2}{2\tau^2} + \text{const}$, which adds $\lambda \|\theta\|_2^2$ to the negative log-likelihood.

### Detailed Mechanics
1. **MLE vs. MAP:** MLE maximizes data likelihood $\prod_i p(x_i \mid \theta)$, which can overfit small samples (e.g., predicting $p=1.0$ after 3/3 heads). MAP multiplies by a prior $p(\theta)$—a Beta($\alpha, \beta$) prior adds pseudo-counts $(\alpha-1, \beta-1)$ to Bernoulli trials, while a Gaussian prior $\mathcal{N}(0, \tau^2 I)$ yields L2 regularization.
2. **Bias-Variance Trade-off:** $\mathbb{E}[(y - \hat{f}(x))^2] = \operatorname{Bias}^2 + \operatorname{Variance} + \sigma_\epsilon^2$. Regularization increases bias slightly to dramatically cut variance.
3. **Hypothesis Testing & Multiple Comparisons:** Testing 20 prompt variants at $\alpha=0.05$ expects 1 false positive by chance alone; apply Bonferroni ($lpha/m$) or Benjamini–Hochberg FDR control.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
Observed 70 successes in 100 trials: $\hat{p}_{\text{MLE}} = 0.70$, $\text{SE} = \sqrt{0.7\cdot 0.3 / 100} \approx 0.0458$, 95% Wald CI $= [0.610, 0.790]$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
LLM/RAG A/B testing, model calibration, regularization as Bayesian priors, bootstrap confidence intervals for eval metrics.

## 9. Limitations & Failure Modes
p-hacking and multiple comparisons inflate false-positive rates; Wald CIs break near $p=0$ or $p=1$ (use Wilson or bootstrap).

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Wasserman, *All of Statistics*; Casella & Berger, *Statistical Inference*.

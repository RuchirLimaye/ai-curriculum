# 05 - Statistical Inference — Worked Examples

## Example 1: MLE vs. MAP on Small Samples
Observed 3 successes in 3 trials:
- $\hat{p}_{\text{MLE}} = 3/3 = 1.00$ (overconfident: assigns 0 probability to future failure).
- With $\text{Beta}(2, 2)$ prior: $\hat{p}_{\text{MAP}} = \frac{3 + 2 - 1}{3 + 2 + 2 - 2} = \frac{4}{5} = 0.80$.

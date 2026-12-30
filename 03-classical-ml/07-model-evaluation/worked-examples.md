# 07 - Model Evaluation — Worked Examples

## Pairwise ROC-AUC
Labels `[0, 0, 1, 1]`, scores `[0.1, 0.2, 0.8, 0.9]`: all $2\times 2 = 4$ positive-negative pairs have $s^+ > s^-$, so $\text{ROC-AUC} = 4/4 = 1.0$.

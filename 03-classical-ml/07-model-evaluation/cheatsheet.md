# 07 - Model Evaluation — Cheatsheet

- **ROC-AUC:** Probability random positive ranks above random negative
- **PR-AUC:** Preferred over ROC-AUC under severe class imbalance
- **Brier Score:** $\frac{1}{n}\sum(p_i - y_i)^2$ (lower is better; measures calibration)

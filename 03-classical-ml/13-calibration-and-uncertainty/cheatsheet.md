# 13 - Model Calibration & Uncertainty Quantification — Cheatsheet

- **ECE:** $\sum_{m=1}^M \frac{|B_m|}{n} |\operatorname{acc}(B_m) - \operatorname{conf}(B_m)|$.
- **Conformal Prediction (Split):** Output prediction set $C(x) = \{y : s(x, y) \le \hat{q}_{1-\alpha}\}$ guaranteeing $P(Y_{\text{new}} \in C(X_{\text{new}})) \ge 1 - \alpha$ under exchangeability.

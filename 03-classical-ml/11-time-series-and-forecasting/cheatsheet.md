# 11 - Time-Series Analysis & Forecasting — Cheatsheet

- **Stationarity (Weak):** Constant mean $\mu$, constant variance $\sigma^2$, autocovariance $\gamma(h)$ depends only on lag $h$.
- **AR($p$):** $y_t = c + \sum_{i=1}^p \phi_i y_{t-i} + \epsilon_t$.
- **SES:** $\hat{y}_{t+1|t} = \alpha y_t + (1 - \alpha)\hat{y}_{t|t-1}$, $\alpha \in (0, 1]$.
- **sMAPE:** $\frac{100\%}{n}\sum \frac{|y_t - \hat{y}_t|}{(|y_t| + |\hat{y}_t|)/2}$ (fixes MAPE blow-up at $y_t = 0$).

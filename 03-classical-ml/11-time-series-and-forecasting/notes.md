# 11 - Time-Series Analysis & Forecasting — Notes

## 1. Problem Statement
Forecast future values and detect anomalies in temporally ordered, autocorrelated data without leaking future observations.

## 2. Prerequisites
[02-regression](../02-regression/README.md), [09-model-selection](../09-model-selection/README.md)

## 3. Intuitive Explanation
Unlike i.i.d. tabular data, time series exhibit trend, seasonality, and autocorrelation. Classical models (AR/MA/ARIMA/SARIMA, exponential smoothing) model linear temporal dependence explicitly; ML/DL models (lag-feature GBDTs, LSTMs, Transformers) capture non-linear multivariate interactions.

## 4. Formal Definition
- **Stationarity (Weak):** Constant mean $\mu$, constant variance $\sigma^2$, autocovariance $\gamma(h)$ depends only on lag $h$.
- **AR($p$):** $y_t = c + \sum_{i=1}^p \phi_i y_{t-i} + \epsilon_t$.
- **SES:** $\hat{y}_{t+1|t} = \alpha y_t + (1 - \alpha)\hat{y}_{t|t-1}$, $\alpha \in (0, 1]$.
- **sMAPE:** $\frac{100\%}{n}\sum \frac{|y_t - \hat{y}_t|}{(|y_t| + |\hat{y}_t|)/2}$ (fixes MAPE blow-up at $y_t = 0$).

## 5. Mathematical Derivation
### Exponential Smoothing as Infinite Geometric Lag
Expanding $\hat{y}_{t+1|t} = \alpha y_t + (1-\alpha)\hat{y}_{t|t-1}$ recursively:
$$\hat{y}_{t+1|t} = \sum_{k=0}^{\infty} \alpha(1-\alpha)^k y_{t-k}, \quad \sum_{k=0}^{\infty}\alpha(1-\alpha)^k = 1.$$

## 6. Worked Examples
With $\alpha=0.5$ and series $[10, 12, 14]$: $\hat{y}_1=10$, $\hat{y}_2 = 0.5(12) + 0.5(10) = 11$, $\hat{y}_3 = 0.5(14) + 0.5(11) = 12.5$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
IoT/industrial sensor forecasting, capacity planning, anomaly detection (rolling z-score / residual threshold), online concept-drift monitoring.

## 9. Limitations & Failure Modes
MAPE divides by $|y_t|$ (undefined at $0$ and asymmetric: over-forecasts penalized more than under-forecasts). Random K-Fold leaks future into past.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Hyndman & Athanasopoulos, *Forecasting: Principles and Practice* (OTexts); Box & Jenkins, *Time Series Analysis*.

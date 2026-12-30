# Quest 11: The Temporal Forecaster ⏳

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/02-regression`, `09-model-selection`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — Time-Series CV, Temporal Leakage)

---

## 1. 🎯 The Hook: Predicting Next Hour's Taxi Demand Without Peeking at Tomorrow

Suppose you aggregate `2017_Yellow_Taxi_Trip_Data.csv` into **hourly trip counts**. If you use random `train_test_split`, your model sees **3 PM and 5 PM** in training and predicts **4 PM** in testing—cheating with the future!

In time series, **time flows one way**. Today you'll build **lag features** and **expanding-window CV** from scratch, and beat the naive persistence baseline (`y_t = y_{t-1}`) on hourly NYC Taxi demand.

---

## 2. 🧸 Toy World: Looking in the Rearview Mirror

| Concept | Toy Analogy | Rule |
|---|---|---|
| **Lag Features** | Driving by looking at the last 1, 2, and 24 hours | Only use $t - k$ ($k \ge 1$) to predict $t$ |
| **Rolling Mean** | Smooth out jittery traffic over the past 3 hours | Must be computed strictly *before* $t$ (`shift(1).rolling(...)`) |
| **TimeSeriesSplit** | Walk-forward diary: train on Jan–Mar, test Apr; train Jan–Apr, test May | Never shuffle! |
| **Persistence Baseline** | "Tomorrow's weather = today's weather" ($\hat{y}_t = y_{t-1}$) | Always benchmark against this! |

---

## 3. ✋ Unplugged: Build a Lag Matrix by Hand

Series: $y = [10, 12, 15, 14, 18]$ at $t = 0, 1, 2, 3, 4$. With lags `[1, 2]`:
- At $t=2$: $x_2 = [y_1, y_0] = [12, 10]$, target $y_2 = 15$.
- At $t=3$: $x_3 = [y_2, y_1] = [15, 12]$, target $y_3 = 14$.
- At $t=4$: $x_4 = [y_3, y_2] = [14, 15]$, target $y_4 = 18$.
Notice we drop $t=0, 1$ because their lags don't exist yet!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `create_lag_features(series, lags)` and `expanding_window_cv_mse(series, lags, fit_fn, pred_fn, n_splits)`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): loads `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv` (with synthetic diurnal fallback), aggregates hourly trip counts, builds lag-1/2/24 features, compares `Ridge` vs. naive persistence across `TimeSeriesSplit`, and saves [assets/taxi_hourly_forecast.png](assets/taxi_hourly_forecast.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Shuffled K-Fold:** Replace `TimeSeriesSplit` with `KFold(shuffle=True)`. Validation RMSE drops artificially because future hours leak into training.
2. **Unshifted Rolling Mean:** Compute `series.rolling(3).mean()` *without* `.shift(1)`—now $y_t$ is inside its own feature!
3. **Non-Stationary Trend:** Fit an un-differenced AR model on a series with a linear upward trend, then forecast 50 steps ahead.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Autoregressive Model $\text{AR}(p)$:**
  $$y_t = c + \sum_{k=1}^p \phi_k y_{t-k} + \varepsilon_t$$
- **Weak Stationarity:** $\mathbb{E}[y_t] = \mu$, $\text{Var}(y_t) = \sigma^2$, and $\text{Cov}(y_t, y_{t-k}) = \gamma(k)$ depend only on lag $k$, not $t$. Differencing ($\Delta y_t = y_t - y_{t-1}$) removes linear trends.
- **Walk-Forward / Expanding-Window CV:** For fold $j$, $\mathcal{T}_j = \{1, \dots, t_j\}$ and $\mathcal{V}_j = \{t_j + 1, \dots, t_j + h\}$, guaranteeing $\max \mathcal{T}_j < \min \mathcal{V}_j$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Why is shuffling a time-series dataset like reading the end of a mystery book before guessing the culprit?
2. **Interview version:** *"How do you prevent data leakage when creating rolling-mean and lag features, and why must you always compare against a naive persistence baseline?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — build a leak-free lag forecaster that beats the naive persistence RMSE on the final chronological test window.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

# Quest 08: The Signal Alchemist 🧪

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/02-regression`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` & `Machine Learning` — Feature Engineering, Scaling, Leakage)

---

## 1. 🎯 The Hook: Midnight Is 1 Hour Away From 11 PM, Not 23 Hours

In `2017_Yellow_Taxi_Trip_Data.csv`, `tpep_pickup_datetime` gives you hour `23` (11 PM) and hour `0` (midnight). If you feed raw integer hour into Ridge Regression, the model thinks **11 PM and midnight are 23 units apart**—the farthest possible times!

Good features often beat fancier models. Today you'll build **scalers**, **imputers**, and **cyclical sin/cos encoders** from scratch, and wire a leak-free `ColumnTransformer` on real NYC Yellow Taxi trips.

---

## 2. 🧸 Toy World: Turning Raw Ore into Gold Coins

| Raw Signal | Problem for Linear/Distance Models | Engineered Feature |
|---|---|---|
| Hour `0..23` | `23` and `0` look far apart | $(\sin(2\pi h/24), \cos(2\pi h/24))$ on a clock circle |
| `trip_distance` + `duration` | Linear model misses speed (`dist / duration`) | Ratio / interaction `avg_speed_mph` |
| Missing `NaN` values | Breaks `Ridge` / `SVM` | Train-only `SimpleImputer(strategy="median")` |
| `VendorID` (`1, 2`) | Treating IDs as numbers implies `2 > 1` | `OneHotEncoder` |

---

## 3. ✋ Unplugged: Clock Math & Z-Scores by Hand

1. **Cyclical Hour:** At `h = 6` (6 AM), $\theta = 2\pi \cdot \frac{6}{24} = \frac{\pi}{2} \implies (\sin\theta, \cos\theta) = \mathbf{(1, 0)}$. At `h = 0` and `h = 24`, both map to $\mathbf{(0, 1)}$!
2. **Standardization:** Training values `[10, 20, 30]` have $\mu = 20, \sigma = \sqrt{\frac{100+0+100}{3}} = 8.165$. A test value `x = 20` maps to `0.0` using **training** $\mu, \sigma$ only.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `StandardScalerScratch`, `MinMaxScalerScratch`, `mean_imputer_scratch`, and `cyclical_encode`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): loads `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv` (with synthetic fallback), engineers `duration_min`, `hour_sin`, `hour_cos`, and `OneHotEncoder("RatecodeID")`, compares raw vs. engineered `Ridge` RMSE, and saves [assets/feature_engineering_impact.png](assets/feature_engineering_impact.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Target-Leakage Feature:** Add `tip_pct = tip_amount / fare_amount` to `X`. Offline RMSE drops to `~0.0`, production crashes!
2. **Imputer Leakage:** Impute missing values using the full dataset mean before `train_test_split`.
3. **High-Cardinality One-Hot Explosion:** One-hot encode raw `PULocationID` without grouping rare categories on tiny data—watch `d` explode and Ridge overfit.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Z-Score Standardization:** $z_j = \frac{x_j - \mu_{j,\text{train}}}{\sigma_{j,\text{train}}}$ ensures $\mathbb{E}[z_j]=0, \text{Var}(z_j)=1$ on the training split.
- **Cyclical Embedding:** $\phi(t) = \left(\sin\frac{2\pi t}{P}, \cos\frac{2\pi t}{P}\right)$ maps $\mathbb{R} / P\mathbb{Z} \hookrightarrow S^1 \subset \mathbb{R}^2$ isometrically with $\|\phi(t)\|_2 = 1$ and $\phi(t_1)\cdot\phi(t_2) = \cos\frac{2\pi(t_1-t_2)}{P}$.
- **Feature Selection Taxonomy:** **Filter** (correlation / mutual info), **Wrapper** (RFE), **Embedded** (Lasso $L_1$ / Tree Gini importance).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Why do we turn "hour of the day" into a clock circle (`sin` and `cos`) instead of using the number 0–23?
2. **Interview version:** *"Why must `SimpleImputer`, `StandardScaler`, and `OneHotEncoder` all live inside a `Pipeline` / `ColumnTransformer`?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — build a leak-free `ColumnTransformer` + `Ridge` pipeline on NYC Taxi features achieving RMSE `< 2.40`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

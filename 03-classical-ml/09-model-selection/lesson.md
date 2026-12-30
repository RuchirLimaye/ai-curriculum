# Quest 09: The Hyperparameter Arena 🏟️

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/02-regression`, `07-model-evaluation`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` & `Machine Learning` — Cross-Validation, Hyperparameter Tuning)

---

## 1. 🎯 The Hook: Tuning Until You Overfit the Validation Set

You split your data once into train and validation, then try 500 hyperparameter combos until validation RMSE drops by 0.02. Did you actually find a better model—or just get lucky on that single validation slice?

Today you'll build **K-Fold Cross-Validation** from scratch, compare **Grid Search** vs. **Random Search**, and keep `StandardScaler` *inside* every CV fold so your validation score never lies.

---

## 2. 🧸 Toy World: Parameters vs. Hyperparameters & Search Strategies

| Search Method | How It Explores | Best When |
|---|---|---|
| **Grid Search** | Checks every point on a fixed $k_1 \times k_2$ grid | 1–2 hyperparameters |
| **Random Search** | Samples random combinations from distributions | 3+ hyperparameters (some matter way more than others!) |
| **Bayesian Opt** | Uses a surrogate model (GP/TPE) of past trials to pick the next trial | Expensive deep/GBDT trainings |

---

## 3. ✋ Unplugged: 3-Fold CV by Hand

Dataset of 6 points: `[0, 1, 2, 3, 4, 5]` split into 3 folds: `F1=[0,1]`, `F2=[2,3]`, `F3=[4,5]`.
- Round 1: Train on `F2+F3`, validate on `F1` → MSE = `e1`.
- Round 2: Train on `F1+F3`, validate on `F2` → MSE = `e2`.
- Round 3: Train on `F1+F2`, validate on `F3` → MSE = `e3`.
- **CV Score** $= \frac{e_1 + e_2 + e_3}{3}$, plus standard deviation across folds to measure stability!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `kfold_indices(n, k, seed)` and `cross_val_mse_scratch(X, y, fit_fn, pred_fn, k)`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): loads `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv` (with synthetic fallback), runs `GridSearchCV` over `Ridge` `alpha` inside a `Pipeline` and `RandomizedSearchCV` over `GradientBoostingRegressor`, plotting CV curves to [assets/cv_model_selection.png](assets/cv_model_selection.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Pre-CV Scaling Leakage:** Fit `StandardScaler` on `X_train` *before* passing to `cross_val_score` instead of using a `Pipeline`.
2. **Shuffled Time-Series CV:** Use standard `KFold(shuffle=True)` on time-ordered data—future leaks into past!
3. **Grid Waste:** Put 10 values on an irrelevant hyperparameter and 2 on the important one (`10×2=20` trials only tests 2 values of the important knob, whereas 20 random draws test 20!).

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Why Random Search Beats Grid Search (Bergstra & Bengio, 2012):** If only 1 of $d$ hyperparameters strongly affects loss, an $m^d$ grid only explores $m$ distinct values of the critical knob, while $m^d$ random samples explore $m^d$ distinct values!
- **3-Way Split (Train / CV / Held-Out Test):** Hyperparameter selection optimizes $\hat{R}_{\text{CV}}(\lambda)$, which introduces selection bias; a **never-touched test set** gives an unbiased final estimate.
- **CV Variants:** `StratifiedKFold` (preserves class proportions), `GroupKFold` (prevents user/trip-ID leakage), `TimeSeriesSplit` (expanding past window).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Why is 5-Fold Cross-Validation fairer than grading a model on just one quiz?
2. **Interview version:** *"Why does `GridSearchCV(Pipeline([('scaler', StandardScaler()), ('ridge', Ridge())]))` prevent leakage, whereas scaling before `GridSearchCV` causes leakage?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — tune a leak-free `Pipeline` with `GridSearchCV` on NYC Taxi data to beat `RMSE < 2.50`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

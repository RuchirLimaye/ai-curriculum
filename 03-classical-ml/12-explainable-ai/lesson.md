# Quest 12: The Glass Box 🔍

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/04-tree-based-models`, `07-model-evaluation`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — Feature Importance, Interpretability)

---

## 1. 🎯 The Hook: Your Model Is Accurate—But *Why* Did It Say That?

A Gradient Boosting model predicts NYC Yellow Taxi tips with low RMSE, and a regulator or product manager asks: *"Which feature drives the prediction, and how does tip change as fare increases?"*

Tree Gini importance lies when features are high-cardinality or correlated. Today you'll build **Permutation Importance** and **Partial Dependence Plots (PDP)** from scratch, verify them against `sklearn.inspection`, and catch collinearity traps on real NYC Taxi trips.

---

## 2. 🧸 Toy World: Shuffling One Column & Freezing the Rest

| XAI Method | How It Works | Scope | Watch Out For |
|---|---|---|---|
| **Permutation Importance** | Shuffle column $j$ on the **test/val** set; measure how much error jumps | Global | Collinear features split importance |
| **Partial Dependence (PDP)** | Set column $j$ to grid value $v$ for all rows, predict, average | Global | Evaluates unrealistic combinations if features correlate |
| **SHAP (Shapley Values)** | Fairly credits each feature's marginal contribution across all coalitions | Local & Global | Exponential exact cost (TreeSHAP is fast) |

---

## 3. ✋ Unplugged: Permutation Importance by Hand

Model $f(x_1, x_2) = 2x_1$ (ignores $x_2$). Baseline test MSE = `0.00`.
- Shuffle $x_2$: predictions don't change → MSE still `0.00` → Importance($x_2$) = **0.00**.
- Shuffle $x_1$: predictions break → MSE jumps to `4.50` → Importance($x_1$) = **+4.50**.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `permutation_importance_scratch` and `partial_dependence_1d_scratch`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): trains a `RandomForestRegressor` on `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv` (with synthetic fallback + an injected random `noise_feature`), computes `sklearn.inspection.permutation_importance` and `partial_dependence`, and saves [assets/xai_permutation_and_pdp.png](assets/xai_permutation_and_pdp.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Gini vs. Permutation on Noise:** Add a high-cardinality random ID column—tree Gini importance ranks it high, while **test-set** Permutation Importance exposes it as `~0`!
2. **Train-Set Permutation:** Run permutation importance on `X_train` instead of `X_test`. Overfit models claim noise features are "important."
3. **Collinear Twins:** Duplicate `fare_amount` as `fare_copy = fare_amount + 0.001*noise`. Both drop ~50% in permutation importance!

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Permutation Importance:**
  $$I_j = \mathbb{E}_{\pi_j}\left[\mathcal{L}(y, \hat{f}(X^{\pi_j}))\right] - \mathcal{L}(y, \hat{f}(X))$$
- **Partial Dependence Function:**
  $$\hat{f}_S(x_S) = \mathbb{E}_{X_C}\left[\hat{f}(x_S, X_C)\right] \approx \frac{1}{n}\sum_{i=1}^n \hat{f}(x_S, x_C^{(i)})$$
- **Shapley Value Axioms (Efficiency, Symmetry, Dummy, Additivity):**
  $$\phi_j = \sum_{S \subseteq F \setminus \{j\}} \frac{|S|!(|F|-|S|-1)!}{|F|!} \left[v(S \cup \{j\}) - v(S)\right]$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain Permutation Importance using the idea of blindfolding one player on a basketball team.
2. **Interview version:** *"Why can Random Forest Gini importance be misleading compared to test-set Permutation Importance, and what happens to Permutation Importance when two features are strongly correlated?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — use `permutation_importance` to identify the top drivers and prove an injected noise feature has near-zero importance.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

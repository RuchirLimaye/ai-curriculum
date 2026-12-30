# Quest 04: The Decision Forest 🌲

> **Chapter:** Classical ML · **XP:** 120 · **Time:** ~6 hours  
> **Prerequisites:** `03-classical-ml/03-classification`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — Decision Trees, Random Forest, Gradient Boosting)

---

## 1. 🎯 The Hook: One Overconfident Judge vs. a Wise Committee

A single Decision Tree with unlimited depth is like a detective who memorizes every suspect's shoe size, hair color, and favorite coffee—getting **100%** on past cases and failing on new ones.

How do we keep the power of non-linear, axis-aligned rules without the brittle overfitting? We build two opposite ensembles: **Random Forest** (parallel wisdom of diverse trees, reducing *variance*) and **Gradient Boosting** (sequential residual correction, reducing *bias*).

---

## 2. 🧸 Toy World: Twenty Questions, Crowd Wisdom, and Relay Race

| Method | Analogy | Primary Error Reduced |
|---|---|---|
| **Decision Tree** | Game of 20 Questions (greedy axis splits) | High variance when deep |
| **Random Forest** | 100 independent juries voting on bootstrap samples + random feature subsets | **Variance** (Bagging) |
| **Gradient Boosting** | Relay race where each runner fixes the previous runner's remaining error | **Bias** (Sequential Boosting) |

---

## 3. ✋ Unplugged: Compute Gini & 1 Boosting Step by Hand

1. **Gini Impurity:** A node has 3 positives and 1 negative ($p_1 = 0.75, p_0 = 0.25$).
   $$\text{Gini} = 1 - (0.75^2 + 0.25^2) = 1 - (0.5625 + 0.0625) = \mathbf{0.375}$$
   If a split separates them into pure `[3, 0]` (Gini 0) and `[0, 1]` (Gini 0), **Information Gain = 0.375**!
2. **Gradient Boosting:** True targets $y = [10, 14]$. Initial prediction $F_0 = \bar{y} = 12$. Residuals $r = y - F_0 = [-2, +2]$. Fit weak tree $h_1(x) \approx r$, update $F_1 = F_0 + \eta h_1(x)$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `gini_impurity(y)` & `entropy_impurity(y)`
- `DecisionTreeClassifierScratch(max_depth)` (greedy CART split search)
- `GradientBoostingRegressorScratch(n_estimators, lr)` (sequentially fits 1-D/multi-D decision stumps to negative MSE gradients = residuals)

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): compares `DecisionTreeClassifier`, `RandomForestClassifier`, and `GradientBoostingClassifier` on `load_breast_cancer()` across tree depth / ensemble size, saving [assets/tree_vs_forest_vs_gb.png](assets/tree_vs_forest_vs_gb.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Unconstrained Tree:** Fit `DecisionTreeClassifier(max_depth=None)` vs. `max_depth=4`. Watch training accuracy hit `1.00` while test accuracy drops.
2. **Boosting Learning Rate Explosion:** Set `learning_rate=2.0` with `n_estimators=100` in `GradientBoostingClassifier`.
3. **Extrapolation Trap:** Train a Decision Tree Regressor on $x \in [0, 10]$ for $y = 2x$ and predict at $x = 20$. Trees predict flat constants outside the training range!

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Gini & Entropy:**
  $$\text{Gini}(S) = 1 - \sum_{c} p_c^2, \qquad H(S) = -\sum_{c} p_c \log_2 p_c$$
- **Bagging Variance Reduction:** For $B$ identically distributed trees with variance $\sigma^2$ and pairwise correlation $\rho$,
  $$\text{Var}\left(\frac{1}{B}\sum_{b=1}^B T_b\right) = \rho\sigma^2 + \frac{1-\rho}{B}\sigma^2$$
  Random feature subsampling (`max_features="sqrt"`) shrinks $\rho$, making Random Forests far stronger than plain bagging.
- **Gradient Boosting (Functional Gradient Descent):** At step $m$, compute pseudo-residuals $r_{im} = -\left[\frac{\partial \ell(y_i, F(x_i))}{\partial F(x_i)}\right]_{F=F_{m-1}}$ (for MSE, $r_{im} = y_i - F_{m-1}(x_i)$), fit weak learner $h_m(x)$ to $r_m$, and update $F_m(x) = F_{m-1}(x) + \eta h_m(x)$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain the difference between Random Forest and Gradient Boosting using a sports or classroom analogy.
2. **Interview version:** *"Why don't tree-based models need feature scaling, and why can't they extrapolate a linear trend beyond training $x$?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — tame an overfitting single tree using Random Forest or Gradient Boosting to beat `0.93` test accuracy.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

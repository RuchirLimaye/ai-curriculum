# Quest 01: The Generalization Compass 🧭

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `01-foundations`, `02-mathematics-for-ai`  
> **Sources:** Own notes (`Learnings/Machine Learning` §1, `01_Machine_Learning` §1)

---

## 1. 🎯 The Hook: Memorizing the Practice Exam

Imagine a student who memorizes every answer key from last year's practice test. They score **100%** on the practice test—and **42%** on the real exam.

Machine Learning models do the exact same thing. In `2017_Yellow_Taxi_Trip_Data.csv`, a degree-12 polynomial can wiggle through training trips with near-zero training error, then explode on new rides. Today you'll build the **Generalization Compass**: splitting data *before* fitting, measuring train vs. test error, and spotting **underfitting** vs. **overfitting** before your model ships.

---

## 2. 🧸 Toy World: Tom Mitchell's E-T-P Recipe

A program learns from **Experience ($E$)** on **Task ($T$)** measured by **Performance ($P$)** if $P$ on $T$ improves with $E$.

| Learning Paradigm | Data ($E$) | Goal ($T$) | Toy Analogy |
|---|---|---|---|
| **Supervised** | Labeled $(x, y)$ | Predict $y$ from $x$ | Flashcards with answers on the back |
| **Unsupervised** | Unlabeled $x$ | Find hidden structure | Sorting a pile of LEGOs by shape |
| **Reinforcement** | States + Rewards | Maximize long-term reward | Training a dog with treats |

---

## 3. ✋ Unplugged: Spot the Overfit by Hand

Four points: $(1, 2.1), (2, 3.9), (3, 6.2), (4, 7.8)$.
1. **Model A (Constant $\hat{y}=5.0$):** Errors $[-2.9, -1.1, +1.2, +2.8]$ → **Underfitting** (high bias, misses the slope).
2. **Model B (Line $\hat{y}=2x$):** Errors $[-0.1, +0.1, -0.2, +0.2]$ → **Good generalization** (captures signal, ignores noise).
3. **Model C (Degree-3 cubic):** Passes through all 4 points with **0.0** training error, but predicts wild values at $x=5$ → **Overfitting** (high variance).

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `train_test_split_scratch`, `polynomial_features_1d`, `fit_poly_ols`, and `mse`. No `sklearn` allowed—just NumPy matrix solves and reproducible shuffling.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): loads `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv` (with synthetic fallback), sweeps polynomial degrees $1 \dots 12$ using `sklearn.preprocessing.PolynomialFeatures` + `LinearRegression`, and saves the U-shaped test-error curve to [assets/bias_variance_curve.png](assets/bias_variance_curve.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Test-Set Contamination:** Fit `StandardScaler` on the *entire* dataset before splitting. Watch how optimistic validation becomes when test statistics leak into training.
2. **Tiny-Sample Degree-10:** Take only 15 taxi trips and fit degree 10. Observe training MSE drop toward 0 while test MSE explodes.
3. **Garbage-In Target:** Shuffle `y_train` randomly and fit a flexible model. Training error still drops—proving low training error alone never proves learning!

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Empirical Risk Minimization (ERM):** True risk $R(h) = \mathbb{E}_{(x,y)\sim \mathcal{D}}[\ell(h(x), y)]$ is unknown, so we minimize empirical risk $\hat{R}_n(h) = \frac{1}{n}\sum_{i=1}^n \ell(h(x_i), y_i)$ on a held-out-free training split.
- **Generalization Gap:** $R(h) - \hat{R}_n(h)$ grows with model capacity (VC dimension / degree) and shrinks with sample size $n$.
- **Bias–Variance Decomposition (MSE):**
  $$\mathbb{E}[(y - \hat{f}(x))^2] = \underbrace{(\mathbb{E}[\hat{f}(x)] - f(x))^2}_{\text{Bias}^2} + \underbrace{\text{Var}(\hat{f}(x))}_{\text{Variance}} + \underbrace{\sigma^2}_{\text{Irreducible Noise}}$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why a model with 0% training error can still fail completely on tomorrow's data.
2. **Interview version:** *"How do you diagnose whether your model is suffering from high bias vs. high variance, and what concrete action do you take for each?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — build a leak-free `PolynomialFeatures` + `StandardScaler` + `Ridge` pipeline that beats the degree-12 overfit on NYC Taxi data.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

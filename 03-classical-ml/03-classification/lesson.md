# Quest 03: Penguin Detective 🐧 (Arcade A3)

> **Chapter:** Classical ML · **XP:** 120 · **Time:** ~6 hours · **Arcade:** A3  
> **Prerequisites:** `03-classical-ml/02-regression`, `02-mathematics-for-ai/03-probability`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — Logistic Regression, k-NN, Naive Bayes, SVM)

---

## 1. 🎯 The Hook: Four Detectives, One Mystery Species

You find a bird on an Antarctic island with **bill length 44 mm**, **bill depth 15 mm**, and **flipper length 210 mm**. Is it Adelie, Chinstrap, or Gentoo?

Linear regression can't help here—its output is unbounded, and class labels `{0, 1, 2}` aren't numbers you can average. Today you'll build **four classic classifiers** from scratch—**Logistic Regression**, **k-NN**, **Gaussian Naive Bayes**, and **SVM**—and pit them head-to-head in **Arcade A3: Penguin Detective**.

---

## 2. 🧸 Toy World: How Four Classifiers Think

| Classifier | Core Metaphor | Decision Boundary | Needs Scaling? |
|---|---|---|---|
| **k-NN** | "Ask your $k$ nearest neighbors" | Non-linear Voronoi cells | **Yes** |
| **Naive Bayes** | "Multiply independent clue odds" | Quadratic / Linear | No |
| **Logistic Regression** | "Scorecard passed through a sigmoid" | Hyperplane ($w^\top x + b = 0$) | **Yes** (for GD/reg) |
| **SVM** | "Widest street between two gangs" | Max-margin hyperplane / RBF kernel | **Yes** |

---

## 3. ✋ Unplugged: 1 Logistic Step & 1-NN by Hand

1. **Logistic Regression:** Suppose $z = w^\top x + b = 0$. Then $\sigma(0) = \frac{1}{1+e^0} = \mathbf{0.50}$ (decision boundary). If true label $y=1$ and $\hat{p}=0.2$, error is $\hat{p} - y = \mathbf{-0.8}$, pushing $w$ in the direction of $+x$.
2. **k-NN ($k=3$):** Query point has 3 nearest neighbors with labels `[Adelie, Gentoo, Adelie]`. Majority vote → **Adelie**.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `sigmoid` & `fit_logistic_gd` (cross-entropy loss + L2 regularization)
- `knn_predict` (Euclidean distance + majority vote)
- `GaussianNaiveBayesScratch` (log-prior + Gaussian log-likelihood)
- `fit_linear_svm_hinge` (hinge loss subgradient descent)

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): loads Palmer-style penguin measurements (or `sklearn.datasets.load_iris` fallback), compares `KNeighborsClassifier`, `GaussianNB`, `LogisticRegression`, and `SVC(kernel="rbf")`, and plots decision boundaries + test accuracy to [assets/classifier_comparison.png](assets/classifier_comparison.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Unscaled k-NN:** Multiply `flipper_length` by `1000` (mm → µm) and skip `StandardScaler`. Watch k-NN ignore bill measurements completely!
2. **$k=1$ Overfit:** Set `k=1` on noisy data. Training accuracy hits `100%` while test accuracy drops.
3. **Hard-Margin Collapse:** Give Linear SVM overlapping classes with huge `C=1e6` vs. soft `C=1.0`.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Logistic Regression (Log-Odds & Cross-Entropy):**
  $$\log\frac{p}{1-p} = w^\top x + b, \qquad \mathcal{L}_{\text{CE}} = -\frac{1}{n}\sum_{i=1}^n \left[y_i \log \hat{p}_i + (1-y_i)\log(1-\hat{p}_i)\right]$$
  Gradient: $\nabla_w \mathcal{L}_{\text{CE}} = \frac{1}{n} X^\top(\hat{p} - y)$.
- **Naive Bayes:** $\hat{y} = \arg\max_c \left[\log P(c) + \sum_{j=1}^d \log P(x_j \mid c)\right]$ (conditional independence).
- **SVM Margin:** Maximize $\frac{2}{\|w\|_2} \iff \min_{w,b} \frac{1}{2}\|w\|_2^2 + C\sum_{i=1}^n \max(0, 1 - y_i(w^\top x_i + b))$. Kernel trick replaces $x_i^\top x_j$ with $K(x_i, x_j) = \exp(-\gamma \|x_i - x_j\|^2)$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Why does SVM try to build the *widest possible street* between two classes instead of just any dividing line?
2. **Interview version:** *"When would you choose Naive Bayes over Logistic Regression, and why does k-NN struggle in 500 dimensions?"*

---

## 9. 🏆 Boss Fight (Arcade A3)

See [boss-fight/README.md](boss-fight/README.md) — build a leak-free `Pipeline` for Penguin Detective achieving `>= 0.90` test accuracy.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

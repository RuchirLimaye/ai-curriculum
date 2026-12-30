# Quest 07: The Metric Trap ⚖️

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/03-classification`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — Model Evaluation, Advanced Metrics)

---

## 1. 🎯 The Hook: 99% Accuracy, 0% Fraud Caught

Your fraud detector hits **99.0% accuracy** on 10,000 transactions! The catch? Only 100 transactions were fraud, and your model simply predicted **"NOT FRAUD"** for every single row.

Accuracy lies on imbalanced data. Today you'll build **Confusion Matrix**, **Precision**, **Recall**, **F1**, and **ROC-AUC** from scratch, and learn why **Precision-Recall (PR) curves** beat ROC curves when positives are rare.

---

## 2. 🧸 Toy World: The Smoke Alarm & The Spam Filter

| Metric | Question It Answers | High Cost of Missing Positives? |
|---|---|---|
| **Precision** $\frac{TP}{TP+FP}$ | "When the alarm rings, how often is there really a fire?" | Spam filter (don't block real email) |
| **Recall** $\frac{TP}{TP+FN}$ | "Of all real fires, how many did we catch?" | **Cancer / Fraud** (don't miss positives) |
| **F1 Score** $\frac{2PR}{P+R}$ | Harmonic mean (punishes extreme imbalance between P & R) | Imbalanced binary tasks |
| **PR-AUC** | Precision-Recall tradeoff across thresholds | **Best for rare positives (<5%)** |

---

## 3. ✋ Unplugged: Compute Precision, Recall & F1 by Hand

Predictions vs. Ground Truth on 10 items (2 positives, 8 negatives):
- `TP = 1`, `FP = 1`, `FN = 1`, `TN = 7`.
- **Accuracy** $= (1+7)/10 = \mathbf{0.80}$.
- **Precision** $= 1 / (1 + 1) = \mathbf{0.50}$.
- **Recall** $= 1 / (1 + 1) = \mathbf{0.50}$.
- **F1** $= \frac{2 \cdot 0.5 \cdot 0.5}{0.5 + 0.5} = \mathbf{0.50}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `confusion_matrix_binary`, `precision_recall_f1`, `roc_curve_scratch`, and `auc_trapezoid`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): generates a 95:5 imbalanced dataset, compares `DummyClassifier(strategy="most_frequent")` (95% accuracy, 0.0 F1!) against `LogisticRegression`, and plots ROC & PR curves in [assets/roc_and_pr_curves.png](assets/roc_and_pr_curves.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **The Dummy Illusion:** Run `DummyClassifier(strategy="most_frequent")` on 99:1 data. Accuracy is `0.99`, Recall is `0.00`.
2. **Threshold `0.5` Failure:** Keep default `threshold=0.5` on calibrated imbalanced probabilities (`max_prob = 0.42`). Watch Recall collapse until you tune the threshold!
3. **ROC Optimism:** Look at ROC-AUC (`~0.92`) vs PR-AUC (`~0.55`) on 99:1 data—huge `TN` keeps FPR artificially low in ROC.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Harmonic Mean (F1):** $F_1 = \frac{2}{\frac{1}{P} + \frac{1}{R}} = \frac{2TP}{2TP + FP + FN}$. Always $\le$ arithmetic mean $\frac{P+R}{2}$.
- **ROC Curve:** Plots $\text{TPR}(t) = \frac{TP(t)}{P}$ vs. $\text{FPR}(t) = \frac{FP(t)}{N}$ as threshold $t$ sweeps from $1 \to 0$.
- **Probabilistic Meaning of ROC-AUC:** $\text{AUC} = P(\hat{s}(X^+) > \hat{s}(X^-))$—the probability a random positive scores higher than a random negative.
- **Regression Metrics:** $\text{MAE} = \frac{1}{n}\sum |y_i - \hat{y}_i|$ (robust to outliers, predicts median) vs. $\text{RMSE} = \sqrt{\frac{1}{n}\sum(y_i-\hat{y}_i)^2}$ (penalizes large errors, predicts mean) vs. $R^2 = 1 - \frac{\sum(y_i-\hat{y}_i)^2}{\sum(y_i-\bar{y})^2}$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Why is a 99%-accurate fire alarm useless if it never rings?
2. **Interview version:** *"Why can ROC-AUC look misleadingly high on a 1% positive-rate fraud dataset, and how do you pick the production decision threshold?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — tune the classification threshold on imbalanced probabilities to achieve F1 `>= 0.70`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

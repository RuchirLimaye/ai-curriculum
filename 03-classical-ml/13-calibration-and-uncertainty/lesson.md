# Quest 13: The Honest Probabilities 🎯

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `03-classical-ml/07-model-evaluation`, `02-mathematics-for-ai/05-statistical-inference`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` — Calibration)

---

## 1. 🎯 The Hook: When "99% Confident" Only Wins 70% of the Time

A medical classifier outputs `P(disease) = 0.99` for 100 patients—yet only 70 of them actually have the disease! Its **ROC-AUC** might still be `0.95` (ranking is fine), but its **probabilities are lying**.

If you make cost-sensitive decisions, set risk thresholds, or abstain on uncertain cases, you need **calibrated probabilities**. Today you'll build **Brier Score**, **Expected Calibration Error (ECE)**, and **Reliability Diagrams** from scratch, and tame an overconfident `GaussianNB` with `CalibratedClassifierCV`.

---

## 2. 🧸 Toy World: The Weather Forecaster's Promise

| Concept | Toy Analogy | Good Value |
|---|---|---|
| **Perfect Calibration** | On all days the forecaster says "70% rain", it rains 70% of the time | Diagonal $y = x$ |
| **Brier Score** | MSE between predicted probability $\hat{p}_i$ and binary outcome $y_i \in \{0, 1\}$ | Lower is better (`0.0` = perfect) |
| **ECE** | Weighted average gap between bin confidence and bin accuracy | Lower is better (`0.0` = calibrated) |
| **Platt Scaling / Isotonic** | Post-hoc calibrator fit on a **separate** calibration split | Fixes over/under-confidence |

---

## 3. ✋ Unplugged: Compute Brier Score & ECE by Hand

4 predictions: $\hat{p} = [0.9, 0.8, 0.2, 0.1]$ with true labels $y = [1, 0, 0, 0]$.
- **Brier Score:** $\frac{1}{4}\left((0.9-1)^2 + (0.8-0)^2 + (0.2-0)^2 + (0.1-0)^2\right) = \frac{0.01 + 0.64 + 0.04 + 0.01}{4} = \mathbf{0.175}$.
- **2 Bins (`[0, 0.5)` and `[0.5, 1.0]`):**
  - Low bin: avg $\hat{p} = 0.15$, avg $y = 0.0$ (gap `0.15`, weight `2/4`).
  - High bin: avg $\hat{p} = 0.85$, avg $y = 0.5$ (gap `0.35`, weight `2/4`).
  - **ECE** $= 0.5(0.15) + 0.5(0.35) = \mathbf{0.25}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `brier_score_scratch`, `reliability_curve_scratch`, and `expected_calibration_error`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): trains an overconfident `GaussianNB` vs. `CalibratedClassifierCV(GaussianNB(), method="isotonic")` on correlated features, and plots the before/after Reliability Diagram to [assets/reliability_diagram.png](assets/reliability_diagram.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Correlated Naive Bayes:** Give `GaussianNB` 10 duplicated/correlated features—it multiplies the same evidence 10 times and pushes probabilities to `0.0001` or `0.9999`!
2. **Calibrating on Training Data:** Fit `CalibratedClassifierCV` on the *same* data the base model memorized (`cv="prefit"` on train). Calibration overfits!
3. **Isotonic on Tiny Data:** Fit `method="isotonic"` on 30 samples vs. `method="sigmoid"` (Platt scaling)—isotonic step-function overfits small calibration sets.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Calibration Definition:** $\mathbb{P}(Y = 1 \mid \hat{p}(X) = q) = q$ for all $q \in [0, 1]$.
- **Brier Score Decomposition:** $\text{BS} = \text{Reliability} - \text{Resolution} + \text{Uncertainty}$ (proper scoring rule: uniquely minimized by true probabilities).
- **Expected Calibration Error (ECE):**
  $$\text{ECE} = \sum_{b=1}^B \frac{|B_b|}{n} \left|\text{acc}(B_b) - \text{conf}(B_b)\right|$$
- **Platt Scaling (Sigmoid):** $\hat{p}_{\text{cal}} = \sigma(a z + b)$ (2 parameters, low variance); **Isotonic Regression:** non-parametric monotonic step function (needs more data, e.g. $\ge 1000$ calibration samples).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** How can a model have a great ROC-AUC (good ranking) yet still have terrible, dishonest probabilities?
2. **Interview version:** *"When would you choose Platt scaling (`sigmoid`) over `isotonic` regression in `CalibratedClassifierCV`, and why must calibration use held-out/CV folds?"*

---

## 9. 🏆 Boss Fight

See [boss-fight/README.md](boss-fight/README.md) — calibrate an overconfident `GaussianNB` to cut test Brier score and ECE below `0.05`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

# Quest 07: Responsible AI, Fairness & Adversarial Robustness ⚖️

> **Chapter:** Security, Privacy & Governance · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `03-classical-ml/07-model-evaluation`, `11-security-governance/05-data-privacy-and-governance`  
> **Cross-link:** [20-ai-strategy-and-system-design/03-responsible-ai](../../20-ai-strategy-and-system-design/03-responsible-ai/lesson.md)

---

## 1. 🎯 The Hook: Deleting `gender` Doesn't Delete Bias

If historical hiring or lending data favored one group, a model trained to mimic those decisions will **automate discrimination at scale**—even if you drop the protected column (`gender`, `race`), because correlated proxy features (`zip_code`, `college`, `name`) leak it right back. Meanwhile, an attacker can add an imperceptible $\epsilon$-perturbation to an input and flip a classifier's decision with high confidence.

Today you'll implement **Demographic Parity Difference**, **Equalized Odds Difference**, and a **Fast Gradient Sign Method (FGSM) adversarial step** from scratch, and structure a **Model Card** for governance.

---

## 2. 🧸 Toy World: Fairness & Robustness at a Glance

| Concept | Question It Answers | Ideal Value |
|---|---|---|
| **Demographic Parity** | Do both groups receive positive predictions at the same rate? | `0.0` difference |
| **Equalized Odds** | Do both groups have equal TPR *and* equal FPR? | `0.0` max difference |
| **Adversarial Robustness** | Does a tiny $\ell_\infty$ perturbation $\epsilon \cdot \text{sign}(\nabla_x \mathcal{L})$ flip the prediction? | Minimal accuracy drop |
| **Model Card** | What is the model's intended use, subgroup performance, and known limitations? | Documented before release |

---

## 3. ✋ Unplugged: Computing Fairness Gaps by Hand

Suppose a loan classifier predicts `y_pred` for two groups (`A=0` and `A=1`), 4 applicants each:
- Group `0`: `y_true = [1, 1, 0, 0]`, `y_pred = [1, 1, 0, 0]` → Positive rate = `2/4 = 0.50`, `TPR = 1.00`, `FPR = 0.00`.
- Group `1`: `y_true = [1, 1, 0, 0]`, `y_pred = [1, 0, 1, 0]` → Positive rate = `2/4 = 0.50`, `TPR = 0.50`, `FPR = 0.50`.

Notice the trap! **Demographic Parity Difference** is `|0.50 - 0.50| = 0.00` (looks fair!), **but Equalized Odds Difference** is `max(|1.00 - 0.50|, |0.00 - 0.50|) = 0.50`—Group 1 suffers both higher false negatives *and* higher false positives.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `demographic_parity_diff(y_pred, sensitive_attr)` — $|P(\hat{Y}=1 \mid A=1) - P(\hat{Y}=1 \mid A=0)|$ (generalized to max-minus-min across groups).
- `equalized_odds_diff(y_true, y_pred, sensitive_attr)` — $\max\big(\max_{a,b}|\text{TPR}_a - \text{TPR}_b|,\ \max_{a,b}|\text{FPR}_a - \text{FPR}_b|\big)$.
- `adversarial_sign_step(x, grad_x, eps, clip_min=None, clip_max=None)` — single-step FGSM perturbation $x_{\text{adv}} = x + \epsilon \cdot \text{sign}(\nabla_x \mathcal{L})$.

---

## 5. 🏭 Real-World Governance & Model Cards (Track B)

Before deploying high-impact models (credit, hiring, healthcare), pair automated subgroup audits (`Fairlearn` / `AIF360`) with a **Model Card**:
1. **Model Details & Intended Use:** Architecture, version, out-of-scope uses.
2. **Evaluation Data & Subgroup Metrics:** Report accuracy, TPR, FPR, Demographic Parity, and Equalized Odds sliced by protected attributes.
3. **Bias Sources:** Audit for **sampling bias**, **historical bias**, **measurement bias**, and **proxy features**.
4. **Adversarial & Privacy Checks:** Red-team for FGSM/PGD perturbations, prompt injection, and PII memorization (see [20-ai-strategy-and-system-design/03-responsible-ai](../../20-ai-strategy-and-system-design/03-responsible-ai/lesson.md)).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Fairness Through Unawareness:** Drop `gender` from training data while keeping `zip_code` and `occupation`. Measure `equalized_odds_diff`—the disparity persists via proxies.
2. **Global Accuracy Masking:** A dataset is 90% Group 0 and 10% Group 1. Overall accuracy is `92%`, but Group 1 `TPR` is `40%`. Subgroup auditing exposes the hidden failure.
3. **FGSM Epsilon Sweep:** Increase `eps` from `0.01` to `0.10` in `adversarial_sign_step` on a linear/neural classifier—watch clean accuracy collapse under imperceptible $\ell_\infty$ noise.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Demographic Parity Difference:**
  $$\Delta_{\text{DP}} = \max_{a} P(\hat{Y}=1 \mid A=a) - \min_{a} P(\hat{Y}=1 \mid A=a)$$
- **Equalized Odds Difference:**
  $$\Delta_{\text{EO}} = \max\Big(\max_{a,b} |\text{TPR}_a - \text{TPR}_b|,\ \max_{a,b} |\text{FPR}_a - \text{FPR}_b|\Big)$$
  where $\text{TPR}_a = P(\hat{Y}=1 \mid Y=1, A=a)$ and $\text{FPR}_a = P(\hat{Y}=1 \mid Y=0, A=a)$.
- **Fast Gradient Sign Method (FGSM, Goodfellow et al.):**
  $$x_{\text{adv}} = \text{clip}\Big(x + \epsilon \cdot \text{sign}\big(\nabla_x \mathcal{L}(\theta, x, y)\big),\ c_{\min},\ c_{\max}\Big)$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why simply hiding a student's name or gender on a test doesn't stop unfairness if other clues give it away.
2. **Interview version:** *"Why can a model satisfy Demographic Parity yet fail Equalized Odds, and when are fairness metrics mutually incompatible?"*

---

## 9. 🏆 Boss Fight

See [tests/test_quest.py](tests/test_quest.py) — pass all assertions on `demographic_parity_diff`, `equalized_odds_diff`, and `adversarial_sign_step`, including the Demographic-Parity-0 / Equalized-Odds-0.5 trap.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

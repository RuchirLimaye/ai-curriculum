# Quest 05: Signal vs. Noise (Statistical Inference)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `04-probability-theory`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` §3, Part 5 §3.5).

---

## 1. 🎯 The Hook: Did Your Model Actually Improve, or Did You Get Lucky?

You tweak a prompt or a hyperparameter, and accuracy jumps from **81% to 84%** on 100 test examples. Ship it?

Wait: if you flip a fair coin 100 times, getting 53 heads isn't magic—it's noise. **Statistical Inference** is how we separate real signal from random sampling luck, quantify uncertainty with confidence intervals, and understand why **regularization is just a Bayesian prior in disguise (MAP)**.

Today you'll derive the Bias-Variance decomposition by hand, build Welch's $t$-test + Bootstrap CI + Ridge/MAP in 40 lines, match `scipy.stats` and `scikit-learn`, and expose $p$-hacking.

---

## 2. 🧸 Toy World: Dartboards and Shrinking Leashes

```mermaid
flowchart LR
    Data[Sample Data D] --> MLE[MLE: Fit Data Only]
    Data --> MAP[MAP: Fit Data + Prior]
    Prior[Gaussian Prior N 0, tau^2] --> MAP
    MLE -->|Low Bias, High Var| Overfit[Overfitting]
    MAP -->|Slight Bias, Low Var| Generalize[Better Generalization]
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Bias vs. Variance** | Darts clustered off-center (bias) vs. scattered everywhere (variance) | Underfitting vs. overfitting |
| **p-value** | "If nothing changed, how weird is this result?" | A/B testing, feature significance |
| **Bootstrap CI** | Re-drawing marbles from your own bucket 1,000 times to gauge wobble | Uncertainty bounds without Gaussian assumptions |
| **MAP vs. MLE** | Putting a rubber-band leash on weights pulling them toward 0 | **L2 / Ridge regularization** = Gaussian prior |

---

## 3. ✋ Unplugged: Welch's $t$-Test & Bessel's Correction

Suppose Model A scores `[78, 82, 80]` ($\bar{x}_A = 80$, $n_A = 3$) and Model B scores `[84, 88, 86]` ($\bar{x}_B = 86$, $n_B = 3$).

1. **Unbiased variance (divide by $n - 1 = 2$):**
   $$s_A^2 = \frac{(-2)^2 + 2^2 + 0^2}{2} = \mathbf{4}, \qquad s_B^2 = \frac{(-2)^2 + 2^2 + 0^2}{2} = \mathbf{4}.$$
2. **Standard error of difference:**
   $$SE = \sqrt{\frac{4}{3} + \frac{4}{3}} = \sqrt{2.667} \approx 1.633.$$
3. **Test statistic:**
   $$t = \frac{86 - 80}{1.633} \approx \mathbf{3.67}.$$
   The difference is $3.67$ standard errors away from zero—strong signal, not luck!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `sample_stats(x)` — mean, unbiased variance (`ddof=1`), and standard error.
- `welch_t_stat(a, b)` — two-sample $t$-statistic for unequal variances.
- `bootstrap_ci(x, n_boot, alpha)` — percentile bootstrap confidence interval.
- `ridge_map_fit(X, y, lam)` — closed-form MAP / Ridge solution $(X^T X + \lambda I)^{-1} X^T y$.
- Verified in [tests/test_quest.py](tests/test_quest.py) against empirical $\text{Bias}^2 + \text{Var} = \text{MSE}$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Compares `welch_t_stat` with `scipy.stats.ttest_ind(..., equal_var=False)` and `ridge_map_fit` with `sklearn.linear_model.Ridge`.
- Generates [assets/clt_and_bias_variance.png](assets/clt_and_bias_variance.png) showing the Central Limit Theorem turning uniform draws into a bell curve as $n$ grows, and MAP/Ridge shrinking weight norms as $\lambda$ increases.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** running each experiment:

1. **Experiment A — The Small-$n$ Illusion:** Draw two samples of size $n = 4$ from the *same* $\mathcal{N}(0, 1)$ distribution 10 times. *Predict:* How often do the sample means differ by $> 1.0$ just by chance?
2. **Experiment B — $p$-Hacking 20 Noise Features:** Run 20 independent $t$-tests between pure $\mathcal{N}(0, 1)$ noise vectors at $\alpha = 0.05$. *Predict:* What is $1 - 0.95^{20}$, the chance of at least one false "discovery"?
3. **Experiment C — Dropping Bessel's Correction:** Divide by $n$ instead of $n - 1$ on $n = 3$ samples. *Predict:* By what fraction does your variance estimate underestimate the true variance on average?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Bias-Variance Decomposition (Full Derivation)
For any estimator $\hat{\theta}$ of true parameter $\theta$ with $\bar{\theta} = \mathbb{E}[\hat{\theta}]$:
$$\text{MSE}(\hat{\theta}) = \mathbb{E}[(\hat{\theta} - \theta)^2] = \mathbb{E}\big[((\hat{\theta} - \bar{\theta}) + (\bar{\theta} - \theta))^2\big].$$
Expanding the square, the cross-term $2(\bar{\theta} - \theta)\mathbb{E}[\hat{\theta} - \bar{\theta}] = 0$, leaving:
$$\text{MSE}(\hat{\theta}) = \underbrace{(\mathbb{E}[\hat{\theta}] - \theta)^2}_{\text{Bias}^2} + \underbrace{\mathbb{E}[(\hat{\theta} - \bar{\theta})^2]}_{\text{Variance}}.$$

### 7.2 Hypothesis Testing & $p$-Values
Under null hypothesis $H_0$, a test statistic $T(X)$ has a known (or permutation) reference distribution. The $p$-value is $P(|T| \ge |t_{\text{obs}}| \mid H_0)$—the probability of seeing an effect at least as extreme **if $H_0$ were true** (never $P(H_0 \mid \text{data})$!).

### 7.3 MLE vs. MAP (Why Prior = Regularization)
- **MLE:** $\hat{\theta}_{\text{MLE}} = \arg\max_\theta \log P(D \mid \theta)$.
- **MAP:** $\hat{\theta}_{\text{MAP}} = \arg\max_\theta \big[\log P(D \mid \theta) + \log P(\theta)\big]$.  
With Gaussian likelihood $y \sim \mathcal{N}(Xw, \sigma^2 I)$ and Gaussian prior $w \sim \mathcal{N}(0, \tau^2 I)$, maximizing the log-posterior is identical to minimizing:
$$\|y - Xw\|_2^2 + \lambda \|w\|_2^2, \qquad \lambda = \frac{\sigma^2}{\tau^2} \implies \hat{w}_{\text{MAP}} = (X^T X + \lambda I)^{-1} X^T y.$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why checking 20 random coins for a "lucky" one fools you ($p$-hacking) and how Bootstrap CIs measure uncertainty.
2. **Interview version:** *"Derive the connection between MAP estimation with a Gaussian prior and L2 (Ridge) regularization."*

---

## 9. 🏆 Boss Fight: The A/B Test Judge

See [boss-fight/README.md](boss-fight/README.md). Build a permutation-based A/B test judge `ab_test_decision` that catches real treatment lifts while rejecting pure noise, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

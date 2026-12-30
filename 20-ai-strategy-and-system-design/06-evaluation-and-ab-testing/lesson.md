# Quest 06: Evaluation & Online A/B Testing (Power, Z-Tests & SRM)

> **Chapter:** AI Strategy & System Design · **XP:** 120 · **Time:** ~3 hours  
> **Sources:** `_sources/own-notes/learnings/Index.txt` §13 (*Offline vs online evaluation, A/B testing, Benchmarks, Hallucination evaluation*).

---

## 1. 🎯 The Hook: Offline AUC Went Up +2%, Revenue Dropped -3%

Offline metrics (F1, AUC, ROUGE, perplexity) measure **proxy** quality on static datasets. They cannot capture user fatigue, latency sensitivity, or feedback loops. **Online A/B testing** is the gold standard—provided you compute **sample size (power)** upfront, run a valid **z-test**, and catch **Sample Ratio Mismatch (SRM)** before trusting the result.

---

## 2. 📐 A/B Testing Math

- **Required Sample Size per Group (Two-Proportion Test):**
  For baseline conversion $p_0$, minimum detectable effect $\Delta = |p_1 - p_0|$, significance $\alpha$ (typically `0.05`, $z_{1-\alpha/2} \approx 1.96$), and power $1 - \beta$ (typically `0.80`, $z_{1-\beta} \approx 0.8416$):
  $$n \approx \frac{\left(z_{1-\alpha/2}\sqrt{2 \bar{p}(1-\bar{p})} + z_{1-\beta}\sqrt{p_0(1-p_0) + p_1(1-p_1)}\right)^2}{\Delta^2}$$
  where $\bar{p} = \frac{p_0 + p_1}{2}$.
- **Two-Proportion Z-Test:**
  Under $H_0: p_A = p_B$, pooled rate $\hat{p} = \frac{c_A + c_B}{n_A + n_B}$:
  $$z = \frac{\hat{p}_B - \hat{p}_A}{\sqrt{\hat{p}(1 - \hat{p})\left(\frac{1}{n_A} + \frac{1}{n_B}\right)}}, \qquad p\text{-value} = 2\big(1 - \Phi(|z|)\big)$$
- **Sample Ratio Mismatch (SRM):**
  If a 50/50 split yields `50,000` vs. `48,500` users, your randomization or logging is broken! Check with a 1-df $\chi^2$ test: $\chi^2 = \frac{(n_A - E_A)^2}{E_A} + \frac{(n_B - E_B)^2}{E_B}$; if $p < 0.001$, **invalidate the experiment**.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `required_sample_size_per_group(p0, mde, alpha=0.05, power=0.8)`: Computes per-variant sample size $n$.
- `two_proportion_z_test(conv_a, n_a, conv_b, n_b)`: Returns `z_stat`, `p_value`, `lift`, and `significant_05`.
- `check_srm(n_a, n_b, expected_ratio_a=0.5)`: Detects broken traffic splitting via $\chi^2$ test.

---

## 4. 💥 Break It!

1. **Peeking Every Hour:** Stop the test the first time $p < 0.05$ on day 1. Why does your false-positive rate jump from 5% to >25%?
2. **Halving the MDE:** Try detecting a `0.5%` lift instead of `1.0%`. Why does required sample size jump **4×**? ($\propto 1/\Delta^2$!)
3. **Ignore SRM:** A buggy client crashes for 3% of Treatment users before logging. Why does Treatment look artificially *better* or *worse*?

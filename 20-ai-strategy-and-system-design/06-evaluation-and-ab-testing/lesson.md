# Quest 06: Evaluation & Online A/B Testing — Power Math, Z-Tests & SRM

> **Chapter:** AI Strategy & System Design · **XP:** 120 · **Time:** ~3 hours  
> **Sources:** `_sources/_converted/learnings/10_AI_System_Design.md`, `_sources/_converted/genai-with-llms-notes.md` (Week 2).

---

## 1. 🎯 The Hook: Offline AUC Went Up +2%, Revenue Dropped -3%

Offline metrics (AUC, F1, ROUGE, perplexity) measure **proxy** quality on static historical datasets. They cannot capture user fatigue, latency sensitivity, or feedback loops in live traffic. **Online A/B testing** is the gold standard—provided you compute **sample size (power)** upfront, run a valid **two-proportion $z$-test**, and catch **Sample Ratio Mismatch (SRM)** before trusting a single $p$-value.

---

## 2. 📐 A/B Testing Math & Worked Power Calculation

### 1. Required Sample Size per Group (Two-Proportion Test)
Before launching, choose baseline conversion $p_0$, minimum detectable effect (MDE) $\Delta = |p_1 - p_0|$, significance $\alpha = 0.05$ ($z_{1-\alpha/2} \approx 1.96$), and statistical power $1 - \beta = 0.80$ ($z_{1-\beta} \approx 0.8416$):
$$n \approx \frac{\left(z_{1-\alpha/2}\sqrt{2 \bar{p}(1-\bar{p})} + z_{1-\beta}\sqrt{p_0(1-p_0) + p_1(1-p_1)}\right)^2}{\Delta^2}, \qquad \bar{p} = \frac{p_0 + p_1}{2}$$

**Worked Example:** Suppose checkout conversion is $p_0 = 0.10$ (10%), and you want 80% power to detect a $\Delta = +0.01$ (+1% absolute lift to $p_1 = 0.11$):
- $\bar{p} = 0.105 \implies \sqrt{2(0.105)(0.895)} \approx 0.4335$
- $\sqrt{0.10(0.90) + 0.11(0.89)} \approx 0.4335$
- Numerator $\approx (1.96 \times 0.4335 + 0.8416 \times 0.4335)^2 \approx (1.214)^2 \approx 1.474$
- $n \approx \frac{1.474}{0.01^2} \approx \mathbf{14{,}740\text{ users per group}}$ (~29,500 total!).
- **Crucial Scaling Law:** Because $n \propto \frac{1}{\Delta^2}$, cutting the MDE in half ($\Delta = 0.005$) **quadruples** required traffic to ~58,900 per group!

### 2. Two-Proportion Z-Test
Under $H_0: p_A = p_B$, compute pooled conversion $\hat{p} = \frac{c_A + c_B}{n_A + n_B}$:
$$z = \frac{\hat{p}_B - \hat{p}_A}{\sqrt{\hat{p}(1 - \hat{p})\left(\frac{1}{n_A} + \frac{1}{n_B}\right)}}, \qquad p\text{-value} = 2\big(1 - \Phi(|z|)\big)$$
Reject $H_0$ when $p\text{-value} < \alpha$ (typically `0.05`) **and** guardrail metrics (latency `p95`, crash rate, hallucination rate) do not regress.

### 3. Sample Ratio Mismatch (SRM) — The Trust Gate
If you configured a 50/50 split and observe `50,000` users in Control vs. `48,500` in Treatment, **stop and invalidate the test**. Your randomization, bot filter, or client logging is biased!
Check with a 1-degree-of-freedom $\chi^2$ test:
$$\chi^2 = \frac{(n_A - E_A)^2}{E_A} + \frac{(n_B - E_B)^2}{E_B}$$
If $p < 0.001$, **do not ship**—fix the telemetry bug first.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `required_sample_size_per_group(p0, mde, alpha=0.05, power=0.8)`: Computes per-variant sample size $n$.
- `two_proportion_z_test(conv_a, n_a, conv_b, n_b)`: Returns `z_stat`, `p_value`, `lift`, and `significant_05`.
- `check_srm(n_a, n_b, expected_ratio_a=0.5)`: Detects broken traffic splitting via $\chi^2$ test.

---

## 4. 💥 Break It!

1. **Peeking Every Hour:** You check $p$-values daily and stop the moment $p < 0.05$ on day 2. Why does your true false-positive rate jump from `5%` to `>25%`?
2. **Halving the MDE:** Product asks to detect a `0.5%` lift instead of `1.0%`. Why does required sample size jump **4×**?
3. **Ignoring SRM:** A new AI feature crashes on 3% of older iOS devices *before* logging an impression. Why does Treatment look artificially healthier (survivorship bias) or worse?

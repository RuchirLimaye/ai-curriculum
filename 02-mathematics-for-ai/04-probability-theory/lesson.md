# Quest 04: The Uncertainty Engine (Probability Theory)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `01-foundations/04-python-programming`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` §2).

---

## 1. 🎯 The Hook: Updating Beliefs in a Noisy World

Imagine a medical test is **99% accurate**, and you test positive for a rare disease that affects **1 in 1,000** people. What is the probability you actually have the disease?

Most people guess **99%**. The true answer is **under 9%**!

Why? Because **probability isn't just about the test—it's about combining what you knew before (Prior) with new evidence (Likelihood).** Every spam filter, self-driving car sensor, and Bayesian optimizer runs on this exact engine.

Today you'll derive Bayes' theorem by hand, build a Bayesian belief updater in 35 lines, match `scipy.stats.beta` and `scipy.stats.norm`, and build a **Guess My Number Bayesian Bot** that beats a lying oracle.

---

## 2. 🧸 Toy World: The Evidence Scale

```mermaid
flowchart LR
    P[Prior Belief P H] --> M[Multiply by Likelihood P D|H]
    M --> N[Normalize by P D]
    N --> Post[Posterior Belief P H|D]
    Post -.->|Becomes next Prior!| P
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Random Variable $X$** | A mystery box that outputs a number when opened | Data points, labels, and noisy latent variables |
| **Expectation $\mathbb{E}[X]$** | The balance point of a seesaw loaded with probabilities | Average loss / expected reward in RL |
| **Variance $\text{Var}(X)$** | How widely scattered the darts are around the bullseye | Bias-variance tradeoff, uncertainty estimation |
| **Bayes' Theorem** | Updating your suspect list as new clues arrive | Naive Bayes, Bayesian inference, generative models |

---

## 3. ✋ Unplugged: The Rare-Disease Paradox

Let $D = 1$ (sick) with $P(D=1) = 0.001$, so $P(D=0) = 0.999$. Test accuracy: $P(+ \mid D=1) = 0.99$ and false positive rate $P(+ \mid D=0) = 0.01$.

1. **Joint probabilities:**
   - True positive: $P(+, D=1) = 0.99 \times 0.001 = 0.00099$.
   - False positive: $P(+, D=0) = 0.01 \times 0.999 = 0.00999$.
2. **Evidence (total positive rate):**
   $$P(+) = 0.00099 + 0.00999 = 0.01098.$$
3. **Posterior:**
   $$P(D=1 \mid +) = \frac{0.00099}{0.01098} \approx \mathbf{0.0902\ (9.0\%)}.$$
   Even with a 99% accurate test, 91% of positives are false alarms because the disease is so rare!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `bayes_update(prior, likelihood)` — exact discrete posterior normalization.
- `gaussian_pdf(x, mu, sigma)` — 1D Normal density from scratch.
- `expectation_and_variance(probs, values)` — computes $\mathbb{E}[X]$ and $\text{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$.
- `bayesian_coin_grid(heads, tails)` — updates a uniform grid over coin bias $\theta \in [0, 1]$.
- Verified in [tests/test_quest.py](tests/test_quest.py) against probability axioms.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Compares `gaussian_pdf` against `scipy.stats.norm.pdf` and `bayesian_coin_grid` against the exact conjugate `scipy.stats.beta.pdf`.
- Generates [assets/bayesian_updating.png](assets/bayesian_updating.png) showing how a flat prior sharpens around the true coin bias $p=0.7$ after 3, 20, and 100 flips.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** running each experiment:

1. **Experiment A — The Base Rate Fallacy:** Plug `prior = [0.001, 0.999]` and `likelihood = [0.99, 0.01]` into `bayes_update`. *Predict:* Why is the posterior still $< 10\%$?
2. **Experiment B — Zero Prior Trap (Cromwell's Rule):** Set `prior = [0.0, 1.0]` and observe 1,000 heads in a row. *Predict:* Can `bayes_update` ever recover from `0.0`?
3. **Experiment C — Naive Bayes Underflow:** Multiply 200 independent word probabilities of `0.01` in float64 (`0.01 ** 200`). *Predict:* What does Python return, and why do production classifiers add `np.log(p)` instead?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Bayes' Theorem (Derivation)
From conditional probability $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$ and symmetry $P(A \cap B) = P(B \mid A)P(A) = P(A \mid B)P(B)$:
$$P(H \mid D) = \frac{P(D \mid H)\,P(H)}{P(D)}, \qquad P(D) = \sum_{h} P(D \mid h)\,P(h).$$

### 7.2 Expectation & Variance Identity
For discrete $X$ with $\mu = \mathbb{E}[X] = \sum_x x\,P(X=x)$:
$$\text{Var}(X) = \mathbb{E}[(X - \mu)^2] = \mathbb{E}[X^2 - 2\mu X + \mu^2] = \mathbb{E}[X^2] - 2\mu^2 + \mu^2 = \mathbf{\mathbb{E}[X^2] - (\mathbb{E}[X])^2}.$$

### 7.3 Independence & Conditional Independence
Events $A, B$ are independent iff $P(A \cap B) = P(A)P(B)$. Naive Bayes assumes features $x_1, \dots, x_d$ are conditionally independent given class $y$:
$$P(y \mid x_1, \dots, x_d) \propto P(y)\prod_{j=1}^d P(x_j \mid y).$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain Prior, Likelihood, and Posterior using a mystery-box or weather-forecast analogy.
2. **Interview version:** *"Why does a 99%-accurate medical test still yield mostly false positives for a 0.1%-prevalence disease, and how does this connect to precision-recall on imbalanced ML datasets?"*

---

## 9. 🏆 Boss Fight (Arcade A1): Guess My Number Bayesian Bot

See [boss-fight/README.md](boss-fight/README.md). Build a **BayesianNumberBot** that finds a secret number in `1..100` even when the oracle lies 15% of the time, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

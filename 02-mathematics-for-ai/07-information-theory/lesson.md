# Quest 07: Measuring Surprise (Information Theory)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `04-probability-theory`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` Part 5 §3, `Mathematics of Deep Learning` §11.2).

---

## 1. 🎯 The Hook: Why Every Classifier Minimizes Surprise

Why does PyTorch's `CrossEntropyLoss`—not Mean Squared Error—power image classifiers, GPT next-token prediction, and RL policy distillation?

Because **learning is compression**: if you predict the next word well, you aren't surprised very often. **Information Theory** turns "surprise" into an exact number—**Entropy**—and gives us **Cross-Entropy** and **KL Divergence** to measure how far a model's predictions $Q$ are from reality $P$.

Today you'll compute surprise in bits with a pencil, build Entropy, KL Divergence, and Softmax+Cross-Entropy in 35 lines, match `scipy.stats.entropy` and `torch.nn.functional.cross_entropy`, and trigger `NaN` explosions.

---

## 2. 🧸 Toy World: The Surprise-O-Meter

```mermaid
flowchart LR
    P[True Distribution P] --> CE[Cross-Entropy H P, Q]
    Q[Model Distribution Q] --> CE
    CE --> H[Irreducible Surprise H P]
    CE --> KL[Extra Surprise D_KL P || Q]
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Entropy $H(P)$** | How many yes/no questions it takes on average to guess a mystery | Measures uncertainty; RL exploration bonus |
| **Cross-Entropy $H(P, Q)$** | Extra questions wasted when your guessing strategy $Q$ doesn't match reality $P$ | Classification & LLM next-token loss |
| **KL Divergence $D_{KL}(P\|Q)$** | The *pure wasted penalty* above the best possible strategy ($H(P, Q) - H(P)$) | VAE ELBO, PPO policy constraint, knowledge distillation |
| **Jensen's Inequality** | The average of a curved bowl is higher than the bowl at the average | Proves $D_{KL} \ge 0$ and derives the VAE ELBO |

---

## 3. ✋ Unplugged: Bits of Surprise for $P = [0.5, 0.25, 0.25]$

1. **Entropy (base 2 = bits):**
   $$H(P) = -\left(0.5 \log_2 0.5 + 0.25 \log_2 0.25 + 0.25 \log_2 0.25\right) = 0.5(1) + 0.25(2) + 0.25(2) = \mathbf{1.5\text{ bits}}.$$
2. **Suppose your model guesses uniform $Q = [\frac{1}{3}, \frac{1}{3}, \frac{1}{3}]$:**
   $$H(P, Q) = -\sum p_i \log_2 \frac{1}{3} = \log_2 3 \approx \mathbf{1.585\text{ bits}}.$$
3. **KL Divergence (wasted bits):**
   $$D_{KL}(P \| Q) = H(P, Q) - H(P) = 1.585 - 1.500 = \mathbf{0.085\text{ bits}} \ge 0.$$

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `entropy(p)`, `cross_entropy(p, q)`, and `kl_divergence(p, q)` — core information measures in nats.
- `softmax_cross_entropy_and_grad(logits, y_onehot)` — numerically stable log-sum-exp loss and exact gradient $\hat{y} - y$.
- Verified in [tests/test_quest.py](tests/test_quest.py) against Gibbs' inequality ($D_{KL} \ge 0$) and finite differences.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Compares `entropy` and `kl_divergence` against `scipy.stats.entropy`, and `softmax_cross_entropy_and_grad` against `torch.nn.functional.cross_entropy`.
- Generates [assets/entropy_and_kl_asymmetry.png](assets/entropy_and_kl_asymmetry.png) showing binary entropy peaking at $p=0.5$ and how $D_{KL}(P\|Q) \neq D_{KL}(Q\|P)$.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** running each experiment:

1. **Experiment A — The `log(0)` Explosion:** Compute $-\sum p_i \log q_i$ without clipping when $p = [0.5, 0.5]$ and $q = [1.0, 0.0]$. *Predict:* Why does Python return `inf` or `nan`?
2. **Experiment B — KL Asymmetry Trap:** Compare `kl_divergence([0.8, 0.2], [0.2, 0.8])` vs. `kl_divergence([0.2, 0.8], [0.8, 0.2])`—and then try `p = [0.99, 0.01]`, `q = [0.5, 0.5]`. *Predict:* Why is $D_{KL}(P\|Q) \neq D_{KL}(Q\|P)$?
3. **Experiment C — Unstable Softmax Overflow:** Compute `np.exp(logits) / np.sum(np.exp(logits))` on `logits = [1000.0, 1001.0]`. *Predict:* Why does subtracting `np.max(logits)` fix `inf / inf = nan`?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Entropy, Cross-Entropy, and KL Divergence
$$H(P) = -\sum_x P(x)\log P(x), \qquad H(P, Q) = -\sum_x P(x)\log Q(x),$$
$$D_{KL}(P \| Q) = \sum_x P(x)\log\frac{P(x)}{Q(x)} = H(P, Q) - H(P).$$

### 7.2 Gibbs' Inequality via Jensen's Inequality
Since $-\log(\cdot)$ is strictly convex, Jensen's inequality gives:
$$D_{KL}(P \| Q) = \mathbb{E}_P\left[-\log \frac{Q(X)}{P(X)}\right] \ge -\log \mathbb{E}_P\left[\frac{Q(X)}{P(X)}\right] = -\log\left(\sum_x Q(x)\right) = 0,$$
with equality iff $P = Q$.

### 7.3 Softmax + Cross-Entropy Gradient (Full Result)
With $\hat{y}_i = \frac{e^{z_i}}{\sum_j e^{z_j}}$ and one-hot target $y$, $L = -\sum_i y_i \log \hat{y}_i$. Using $\frac{\partial \hat{y}_i}{\partial z_k} = \hat{y}_i(\delta_{ik} - \hat{y}_k)$:
$$\frac{\partial L}{\partial z_k} = -\sum_i y_i (\delta_{ik} - \hat{y}_k) = \hat{y}_k \sum_i y_i - y_k = \mathbf{\hat{y}_k - y_k}.$$
The Jacobian terms cancel cleanly—giving a bounded, non-vanishing gradient!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain Entropy, Cross-Entropy, and why KL Divergence is one-way (asymmetric).
2. **Interview version:** *"Why do we minimize Cross-Entropy with Softmax in classification, and why does its gradient simplify to $\hat{y} - y$?"*

---

## 9. 🏆 Boss Fight: The Distribution Matcher

See [boss-fight/README.md](boss-fight/README.md). Optimize a 4-bin Softmax distribution $Q$ to match a bimodal target $P$ under both Forward KL and Reverse KL, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

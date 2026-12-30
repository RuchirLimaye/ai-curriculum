# Quest 01: Explore or Exploit? (Multi-Armed Bandits)

> **Chapter:** Reinforcement Learning · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `02-mathematics-for-ai`  
> **Sources:** Own notes (`Learnings/07_Reinforcement_Learning` §1, §4).

---

## 1. 🎯 The Hook: You Walk Into a Casino With 5 Slot Machines

Each slot machine (arm) pays out a random reward with an unknown average $\mu_a$. You have 500 pulls:
- Pull only the first machine that gave a win (**pure exploitation**)? You might get stuck on a mediocre machine forever!
- Pull random machines forever (**pure exploration**)? You'll waste half your budget on losers!

Multi-Armed Bandits are the cleanest sandbox for the **exploration–exploitation dilemma** at the heart of all Reinforcement Learning.

---

## 2. 🧸 Toy World: $\varepsilon$-Greedy vs. UCB1

```mermaid
flowchart LR
    S["Estimated Arm Values Q(a)"] --> EG["eps-greedy: random arm w.p. eps"]
    S --> UCB["UCB1: Q(a) + c * sqrt(ln(t) / N(a))"]
    EG --> R["Incremental Update: Q(a) += (r - Q(a)) / N(a)"]
    UCB --> R
```

- **$\varepsilon$-greedy:** Exploits best known arm $1-\varepsilon$ of the time; explores uniformly $\varepsilon$ of the time.
- **UCB1 (Optimism in the Face of Uncertainty):** Adds an uncertainty bonus that shrinks as $N(a)$ grows—automatically exploring uncertain arms without wasting pulls on clearly bad ones!

---

## 3. ✋ Unplugged: 1 Incremental Mean & UCB1 Step by Hand

Suppose at step $t = 10$, Arm 1 has $Q(1) = 0.6$, $N(1) = 4$, and Arm 2 has $Q(2) = 0.4$, $N(2) = 1$, with $c = 1.0$:
1. $\text{UCB}(1) = 0.6 + 1.0 \sqrt{\frac{\ln 10}{4}} \approx 0.6 + 0.76 = \mathbf{1.36}$.
2. $\text{UCB}(2) = 0.4 + 1.0 \sqrt{\frac{\ln 10}{1}} \approx 0.4 + 1.52 = \mathbf{1.92}$ → **Pick Arm 2**!
3. If Arm 2 pays $r = 1.0$: $N(2) \leftarrow 2$, $Q(2) \leftarrow 0.4 + \frac{1.0 - 0.4}{2} = \mathbf{0.70}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `run_epsilon_greedy(means, steps, eps)` and `run_ucb1(means, steps, c)` implement incremental sample-average bandit solvers in NumPy.
- Computes cumulative **regret** $R_T = \sum_{t=1}^T (\mu^* - \mu_{a_t})$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Benchmarks Greedy ($\varepsilon=0$), $\varepsilon$-greedy ($\varepsilon=0.1$), and UCB1 averaged over 30 random seeds on a 5-arm Gaussian bandit.
- Saves cumulative regret curves to [assets/bandit_regret.png](assets/bandit_regret.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Pure Greedy ($\varepsilon = 0$, zero init):** Run `run_epsilon_greedy(..., eps=0.0)`. *Predict:* Why can a single unlucky first pull lock the agent onto a suboptimal arm forever?
2. **Huge Exploration ($\varepsilon = 0.5$):** *Predict:* Why does cumulative regret grow linearly instead of flattening?
3. **UCB1 with $c = 0$:** *Predict:* What does UCB1 collapse to? (Pure greedy!)

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Cumulative Regret:** $R_T = T \mu^* - \mathbb{E}\left[\sum_{t=1}^T r_t\right]$.
- **Lai–Robbins Lower Bound:** Any consistent bandit algorithm must suffer at least $\Omega(\log T)$ regret asymptotically.
- **UCB1 Guarantee:** Choosing $a_t = \arg\max_a \left[Q_t(a) + \sqrt{\frac{2 \ln t}{N_t(a)}}\right]$ achieves $O(\log T)$ regret—matching the information-theoretic lower bound up to constants!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why trying a new restaurant sometimes beats always going to your favorite one, and how UCB1 decides when to try something new.
2. **Interview version:** *"Compare $\varepsilon$-greedy vs. UCB1 in terms of asymptotic regret, and explain why constant $\varepsilon$ suffers linear regret."*

---

## 9. 🏆 Boss Fight: The Adaptive Bandit Agent

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

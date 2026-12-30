# Quest 04: Learning Without a Map (Q-Learning & SARSA)

> **Chapter:** Reinforcement Learning · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `17-specializations/01-reinforcement-learning/03-bellman-and-dp`  
> **Sources:** Own notes (`Learnings/07_Reinforcement_Learning` Part 4 §1–5).

---

## 1. 🎯 The Hook: How Do You Learn a Maze When Nobody Gives You the Map?

Dynamic Programming needed $P(s' \mid s, a)$ and $R$ upfront. In real games and robots, **you don't have the rules**—you just press buttons, observe $(s, a, r, s')$, and learn from experience!

**Temporal-Difference (TD) learning** replaces DP's full expectation with a single sampled step:
- **Q-Learning (Off-Policy):** Updates toward the *best possible* next action $\max_{a'} Q(s', a')$—bold!
- **SARSA (On-Policy):** Updates toward the *actual* next action $a'$ chosen by $\varepsilon$-greedy—cautious!

---

## 2. 🧸 Toy World: The CliffWalking Showdown

```mermaid
flowchart LR
    S["Start (3,0)"] -->|"Q-Learning: hugs cliff edge"| G["Goal (3,11)"]
    S -->|"SARSA: takes safe upper detour"| G
    C["Cliff (3,1..10): -100 reward!"]
```

- Because $\varepsilon$-greedy occasionally takes a random step, hugging the cliff means **sometimes falling off (`-100`)**.
- **Q-Learning** learns the shortest cliff-hugging path (assuming greedy play at test time), while **SARSA** learns the safer upper detour during $\varepsilon$-greedy training!

---

## 3. ✋ Unplugged: 1 Q-Learning vs. SARSA Update by Hand

Suppose $Q(s, a) = 2.0$, $\alpha = 0.5$, $\gamma = 0.9$, $r = -1$, and in $s'$ we have $Q(s', \text{right}) = 10.0$, $Q(s', \text{up}) = 4.0$.
Suppose $\varepsilon$-greedy actually picked $a' = \text{up}$:
- **Q-Learning target:** $r + \gamma \max_{a'} Q(s', a') = -1 + 0.9(10.0) = \mathbf{8.0}$ → $Q(s,a) \leftarrow 2.0 + 0.5(8.0 - 2.0) = \mathbf{5.0}$.
- **SARSA target:** $r + \gamma Q(s', \text{up}) = -1 + 0.9(4.0) = \mathbf{2.6}$ → $Q(s,a) \leftarrow 2.0 + 0.5(2.6 - 2.0) = \mathbf{2.3}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `CliffWalking` implements the classic 4×12 Sutton & Barto cliff gridworld.
- `train_q_learning` and `train_sarsa` implement tabular TD control in NumPy.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains both Q-Learning and SARSA on `CliffWalking` ($\varepsilon = 0.1$) averaged over 15 seeds.
- Plots episode return curves showing SARSA's higher online training return vs. Q-Learning's riskier cliff path in [assets/cliff_q_vs_sarsa.png](assets/cliff_q_vs_sarsa.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Learning Rate $\alpha = 1.0$ in a Stochastic World:** *Predict:* Why do Q-values oscillate wildly instead of averaging noisy rewards?
2. **Zero Exploration ($\varepsilon = 0.0$, zero Q-init):** *Predict:* Why does Q-learning get stuck on the first negative-reward loop?
3. **Maximization Bias:** In a state with 10 noisy actions all with true mean $0$, take $\max_{a'} Q(s', a')$. *Predict:* Why is $\mathbb{E}[\max_a \hat{Q}(a)] > \max_a \mathbb{E}[\hat{Q}(a)]$? (Jensen's inequality → Double Q-Learning!)

---

## 7. 📐 The Math (MIT-Level Rigor)

- **TD Error:** $\delta_t = r_{t+1} + \gamma \max_{a'} Q(s_{t+1}, a') - Q(s_t, a_t)$ (Q-learning) vs. $\delta_t = r_{t+1} + \gamma Q(s_{t+1}, a_{t+1}) - Q(s_t, a_t)$ (SARSA).
- **Why Q-Learning Is Off-Policy:** Behavior policy is $\varepsilon$-greedy; target policy is pure greedy $\pi(s') = \arg\max_{a'} Q(s', a')$.
- **Robbins–Monro Convergence:** Tabular Q-learning converges w.p. 1 to $Q^*$ if every $(s, a)$ is visited infinitely often and $\sum_t \alpha_t = \infty, \sum_t \alpha_t^2 < \infty$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why Q-learning walks right next to the cliff while SARSA walks further away from the edge.
2. **Interview version:** *"Distinguish on-policy SARSA from off-policy Q-learning, explain maximization bias, and explain how Double Q-learning fixes it."*

---

## 9. 🏆 Boss Fight: The Tabular Q-Learning Agent

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

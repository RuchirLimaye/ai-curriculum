# Quest 03: Bellman's Shortcut (Bellman Equations & Dynamic Programming)

> **Chapter:** Reinforcement Learning · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `17-specializations/01-reinforcement-learning/02-mdps-and-gridworld`  
> **Sources:** Own notes (`Learnings/07_Reinforcement_Learning` Part 2 & Part 3).

---

## 1. 🎯 The Hook: How Do You Solve Infinite Futures in One Local Equation?

Simulating every possible future trajectory in a maze takes exponential time.
Richard Bellman's 1957 insight turned infinite-horizon planning into a **one-step local check**:
> *"The value of where you are now equals the immediate reward plus the discounted value of where you land next."*

When you know the map $P(s' \mid s, a)$, iterating this **Bellman Backup** converges to the exact optimal policy $\pi^*$!

---

## 2. 🧸 Toy World: Bellman Backups on a 4×4 Grid

```mermaid
flowchart LR
    V["Current Value Table V_k(s)"] --> B["Bellman Optimality Backup:<br/>max_a sum P(s'|s,a) [R + gamma V_k(s')]"]
    B --> V2["Updated V_{k+1}(s)"]
    V2 -->|"Repeat until ||V_{k+1}-V_k|| < tol"| Pi["Greedy Policy pi*(s)"]
```

- **Value Iteration:** Directly applies the Bellman Optimality operator $T^*$ until convergence, then extracts $\pi^*$.
- **Policy Iteration:** Alternates **Policy Evaluation** ($V^\pi$) and **Policy Improvement** (greedy w.r.t. $V^\pi$) until $\pi$ stops changing.

---

## 3. ✋ Unplugged: 2 Value Iteration Sweeps by Hand

Consider a 3-state line `0 <-> 1 <-> 2(GOAL)`, $\gamma = 0.9$, step reward `-1`, goal reward `+10`, $V(2) = 0$ (terminal):
1. Initialize $V_0 = [0, 0, 0]$.
2. **Sweep 1:**
   - $V_1(1) = \max(-1 + 0.9 \cdot 0,\; 10 + 0.9 \cdot 0) = \mathbf{10.0}$ (go right to goal!).
   - $V_1(0) = \max(-1 + 0.9 \cdot 0,\; -1 + 0.9 \cdot 0) = \mathbf{-1.0}$.
3. **Sweep 2:**
   - $V_2(0) = -1 + 0.9 \cdot V_1(1) = -1 + 9.0 = \mathbf{8.0}$!
Reward information ripples backward from the goal by 1 step per sweep!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `build_gridworld_mdp(size, wall, goal)` constructs the exact transition tensor $P(s, a, s')$ and reward table $R(s, a, s')$.
- `value_iteration(P, R, gamma, tol)` and `policy_iteration(P, R, gamma)` both solve the MDP in NumPy.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Solves a stochastic (slippery) 4×4 GridWorld with Value Iteration.
- Plots the converged value heatmap with optimal policy arrows and Bellman residual convergence in [assets/value_iteration.png](assets/value_iteration.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Set $\gamma = 1.0$ with No Terminal State:** *Predict:* Why does the Bellman operator lose its $\gamma$-contraction guarantee?
2. **Slippery Floor ($p_{\text{slip}} = 0.4$) Near a Cliff:** Add a `-10` trap cell. *Predict:* How does the optimal policy change compared to a deterministic grid? (It detours away from the cliff!)
3. **Stop After 1 Sweep:** Extract $\pi$ from $V_1$. *Predict:* Why do states far from the goal still have random/wrong actions?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Bellman Optimality Equation:**
  $$V^*(s) = \max_{a \in \mathcal{A}} \sum_{s' \in \mathcal{S}} P(s' \mid s, a) \big[ R(s, a, s') + \gamma V^*(s') \big]$$
- **Banach Contraction Theorem:** The Bellman operator $T^*$ is a $\gamma$-contraction in $\ell_\infty$ norm:
  $$\|T^* V_1 - T^* V_2\|_\infty \le \gamma \|V_1 - V_2\|_\infty$$
  guaranteeing a **unique fixed point $V^*$** and geometric convergence from *any* initialization $V_0$!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how Value Iteration works like ripples spreading backward from the treasure chest in a maze.
2. **Interview version:** *"State the Bellman Optimality Equation, explain why Value Iteration is guaranteed to converge for $\gamma < 1$, and compare Value Iteration vs. Policy Iteration."*

---

## 9. 🏆 Boss Fight: The Windy Grid Solver

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

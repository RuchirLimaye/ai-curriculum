# Quest 02: The Agent's World (MDPs & GridWorld)

> **Chapter:** Reinforcement Learning · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `17-specializations/01-reinforcement-learning/01-bandits`  
> **Sources:** Own notes (`Learnings/07_Reinforcement_Learning` §1–6).

---

## 1. 🎯 The Hook: Actions Have Consequences

In Bandits, pulling an arm didn't change the casino. In real life—driving a car, playing chess, or navigating a maze—**every action changes the state you wake up in next**, and rewards can be **delayed**!

A **Markov Decision Process (MDP)** is the formal 5-tuple $(\mathcal{S}, \mathcal{A}, P, R, \gamma)$ that turns sequential decision-making into clean mathematics.

---

## 2. 🧸 Toy World: The 4×4 GridWorld

```mermaid
flowchart LR
    S["State s_t"] -->|"Policy pi(a|s)"| A["Action a_t"]
    A -->|"Transition P(s'|s,a)"| S2["Next State s_{t+1} + Reward r_t"]
    S2 --> S
```

- **Markov Property:** $P(s_{t+1} \mid s_t, a_t, s_{t-1}, \dots) = P(s_{t+1} \mid s_t, a_t)$—the current state holds everything needed to predict the future!
- **Discounted Return:** $G_t = \sum_{k=0}^{\infty} \gamma^k r_{t+k+1}$ with $\gamma \in [0, 1)$.

---

## 3. ✋ Unplugged: Compute Discounted Return $G_0$ by Hand

Suppose an agent takes 3 steps with rewards `[-1, -1, +10]` and $\gamma = 0.9$:
$$G_0 = (-1) + 0.9(-1) + 0.9^2(10) = -1 - 0.9 + 8.1 = \mathbf{6.2}$$
What if $\gamma = 0.0$ (completely myopic)? $G_0 = \mathbf{-1.0}$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `GridWorld` implements a clean 4×4 deterministic/stochastic MDP with walls, step penalty `-1`, trap `-10`, and goal `+10`.
- `discounted_return(rewards, gamma)` computes exact $G_0$ via backward Horner's rule.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Simulates random vs. shortest-path policies on `GridWorld` across $\gamma \in [0.0, 0.99]$ and plots how $\gamma$ changes $G_0$ and episode length in [assets/gridworld_gamma.png](assets/gridworld_gamma.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Set $\gamma = 1.0$ on an Infinite Loop:** Remove the step limit and set $\gamma = 1.0$ with `+1` reward per step. *Predict:* Why does $G_0 \to +\infty$?
2. **Remove Step Penalty (`step_reward = 0`):** *Predict:* Why does the agent wander aimlessly before reaching the goal when $\gamma = 1.0$?
3. **Hide Velocity in CartPole (Break Markov Property):** Give only position $x$ without velocity $\dot{x}$. *Predict:* Can the agent tell which way the pole is falling from one frame?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **MDP Tuple:** $(\mathcal{S}, \mathcal{A}, P, R, \gamma)$ where $P(s' \mid s, a)$ is a transition kernel and $\gamma \in [0, 1)$ guarantees bounded return $|G_t| \le \frac{R_{\max}}{1 - \gamma}$.
- **Recursive Return Identity:** $G_t = r_{t+1} + \gamma G_{t+1}$—the single algebraic trick behind all Bellman equations!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain what the Markov property means using a chess board (you don't need to know the past moves to play from the current board!).
2. **Interview version:** *"Why do we use a discount factor $\gamma < 1$ in MDPs, and what happens when a state representation violates the Markov property?"*

---

## 9. 🏆 Boss Fight: The GridWorld Trajectory Simulator

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

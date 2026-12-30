# Quest 05: Neural Q-Tables (DQN & Arcade A7)

> **Chapter:** Reinforcement Learning · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `17-specializations/01-reinforcement-learning/04-q-learning-and-sarsa`, `04-deep-learning`  
> **Sources:** Own notes (`Learnings/07_Reinforcement_Learning` Part 4 §6–7).

---

## 1. 🎯 The Hook: Why Does Naive Neural Q-Learning Explode?

In CartPole, the state $[x, \dot{x}, \theta, \dot{\theta}]$ is **continuous**—you can't build a Q-table with $\infty$ rows!
So we replace the table with a neural network $Q_\theta(s, a)$.
**Plot twist:** If you just plug a neural net into online Q-learning, training **diverges catastrophically**! Why?
1. Consecutive frames are **correlated** (overfitting to the last 5 seconds).
2. The target $y = r + \gamma \max_{a'} Q_\theta(s', a')$ **moves every time you update $\theta$** (chasing your own tail!).

**DQN (Mnih et al., 2015)** fixed both with **Experience Replay** + a **Frozen Target Network**—powering **Arcade A7**!

---

## 2. 🧸 Toy World: Replay Buffer + Target Network

```mermaid
flowchart LR
    Env["CartPole Env (s, a, r, s', done)"] --> RB["Replay Buffer (Random Minibatches)"]
    RB --> Q["Online Q_theta(s, a)"]
    RB --> QT["Target Q_{theta-}(s', a') (frozen N steps)"]
    Q --> Loss["MSE(Q_theta, r + gamma * max Q_{theta-})"]
    QT --> Loss
```

- **Replay Buffer:** Stores past transitions and samples random minibatches to break temporal correlation.
- **Target Network $\theta^-$:** Updated only every $C$ steps (or via soft Polyak averaging $\theta^- \leftarrow \tau \theta + (1-\tau)\theta^-$), keeping the Bellman target steady.

---

## 3. ✋ Unplugged: 1 DQN Target & Gradient Step by Hand

Suppose batch size = 1, $\gamma = 0.99$, transition $(s, a=1, r=1.0, s', \text{done}=0)$:
1. Online net predicts $Q_\theta(s, 1) = 4.0$.
2. Target net predicts $Q_{\theta^-}(s', 0) = 5.0$, $Q_{\theta^-}(s', 1) = 6.0$.
3. Target $y = 1.0 + 0.99 \times \max(5.0, 6.0) = \mathbf{6.94}$.
4. **Stop-gradient on $y$!** Loss $= (4.0 - 6.94)^2 = 8.64$. Only $\theta$ receives gradients, never $\theta^-$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `CartPoleEnv` implements the classic 4D continuous CartPole physics in NumPy.
- `ReplayBuffer` implements circular O(1) storage and uniform random batch sampling.
- `compute_td_targets(rewards, next_q_values, dones, gamma)` computes masked Bellman targets.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch MLP DQN (`4 -> 64 -> 64 -> 2`) with Replay Buffer, Target Network, and SmoothL1 (Huber) loss on `CartPoleEnv` (**Arcade A7**).
- Plots episode returns + moving average in [assets/dqn_cartpole.png](assets/dqn_cartpole.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Remove Replay Buffer (`batch_size=1`, online):** *Predict:* Why does the network forget earlier states and oscillate?
2. **Remove Target Network (`target_net = online_net`):** *Predict:* Why can Q-values spiral upward uncontrollably?
3. **MSE vs. Huber (SmoothL1) Loss:** Inject a rare `-100` spike reward. *Predict:* Why does Huber loss prevent gradient explosions compared to squared error?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **DQN Loss:**
  $$\mathcal{L}(\theta) = \mathbb{E}_{(s,a,r,s') \sim \mathcal{D}} \left[ \left( r + \gamma (1 - d) \max_{a'} Q_{\theta^-}(s', a') - Q_\theta(s, a) \right)^2 \right]$$
- **Deadly Triad (Sutton & Barto):** Combining **(1) Function Approximation + (2) Bootstrapping + (3) Off-policy learning** can diverge without stabilization (Replay + Target Net + Double DQN).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why a neural network learning to balance a pole needs a "memory diary" (Replay Buffer) and a "frozen study guide" (Target Network).
2. **Interview version:** *"What is the Deadly Triad in RL, and how do Experience Replay and Target Networks stabilize DQN?"*

---

## 9. 🏆 Boss Fight: Arcade A7 — CartPole DQN Agent

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

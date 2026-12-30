# Quest 06: Learning Policies Directly (Policy Gradients, PPO & RLHF)

> **Chapter:** Reinforcement Learning · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `17-specializations/01-reinforcement-learning/05-dqn`  
> **Sources:** Own notes (`Learnings/07_Reinforcement_Learning` + Policy Gradient / PPO / RLHF bridge).

---

## 1. 🎯 The Hook: Why Learn a Q-Table When You Can Push Good Actions Directly?

DQN asks: *"How many points is each action worth?"* and then picks `argmax`. That breaks on continuous actions (robot joint angles) and stochastic games (rock-paper-scissors).

**Policy Gradients (REINFORCE -> PPO -> RLHF)** skip the middleman and optimize $\pi_\theta(a \mid s)$ directly:
- **REINFORCE:** If a trajectory got high return, **increase** $\log \pi_\theta(a_t \mid s_t)$; if it got low return, **decrease** it!
- **Baseline / Advantage:** Subtract the average return $b(s)$ so we only reward actions *better than average* (slashing variance!).
- **PPO + RLHF:** Clip the policy ratio $r_t(\theta)$ so updates don't wreck the policy—the exact algorithm that aligns ChatGPT and Claude with human preferences!

---

## 2. 🧸 Toy World: REINFORCE -> PPO -> RLHF

```mermaid
flowchart LR
    P["Policy pi_theta(a|s)"] -->|"Rollout"| T["Trajectories + Advantage A_t = G_t - V(s_t)"]
    T -->|"PPO Clip(r_t, 1-eps, 1+eps)"| U["Safe Policy Update"]
    U -->|"LLM + Reward Model + KL Penalty"| RLHF["RLHF Alignment"]
```

- **Why PPO Clips:** A huge policy step can collapse $\pi_\theta$ into garbage before new data is collected. Clipping $r_t(\theta) = \frac{\pi_\theta(a|s)}{\pi_{\theta_{\text{old}}}(a|s)}$ to $[1-\varepsilon, 1+\varepsilon]$ keeps updates inside a safe trust region.
- **RLHF:** Treats an LLM as $\pi_\theta(\text{token} \mid \text{prompt})$, scores the response with a learned Reward Model $R_\phi$, and adds a **KL penalty** $\beta D_{\text{KL}}(\pi_\theta \| \pi_{\text{ref}})$ so the LLM stays fluent and doesn't "reward-hack."

---

## 3. ✋ Unplugged: 1 PPO Clipped Surrogate Calculation by Hand

Suppose $\varepsilon = 0.2$ (clip range $[0.8, 1.2]$):
- Case 1 (**Good action**, $A = +2.0$): Ratio $r = 1.5$ (policy jumped 50%!).
  - Unclipped: $1.5 \times 2.0 = 3.0$.
  - Clipped: $\text{clip}(1.5, 0.8, 1.2) \times 2.0 = 1.2 \times 2.0 = \mathbf{2.4}$.
  - $\min(3.0, 2.4) = \mathbf{2.4}$ → **Zero extra incentive** to push $r$ past $1.2$!
- Case 2 (**Bad action**, $A = -2.0$): Ratio $r = 0.5$ (policy already dropped 50%).
  - Clipped to $0.8 \implies 0.8 \times (-2.0) = -1.6$. $\min(-1.0, -1.6) = \mathbf{-1.6}$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `compute_advantages(returns, values)` computes centered advantages $A_t = G_t - V(s_t)$.
- `ppo_clipped_loss(ratios, advantages, eps_clip=0.2)` computes $-\mathbb{E}[\min(r_t A_t, \text{clip}(r_t, 1-\varepsilon, 1+\varepsilon) A_t)]$.
- `rlhf_reward_with_kl(rm_score, logp_policy, logp_ref, beta)` computes $R_\phi(x, y) - \beta (\log \pi_\theta - \log \pi_{\text{ref}})$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch REINFORCE + moving-baseline policy network on `CartPoleEnv` (imported from Quest 05 or standalone).
- Plots episode returns + PPO clip curve in [assets/ppo_policy_grad.png](assets/ppo_policy_grad.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Remove Baseline ($b = 0$) in REINFORCE:** When all rewards are positive (`+1` per step), every action gets pushed up! *Predict:* Why does variance explode without subtracting a baseline?
2. **Remove PPO Clipping ($\varepsilon = \infty$) with Multiple Epochs:** *Predict:* Why can the policy collapse into outputting one degenerate token/action?
3. **Set RLHF KL Penalty $\beta = 0$:** *Predict:* What is **reward hacking** when an LLM optimizes $R_\phi$ with zero KL tether to $\pi_{\text{ref}}$?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Policy Gradient Theorem (Sutton et al.):**
  $$\nabla_\theta J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta} \left[ \sum_{t=0}^{T-1} \nabla_\theta \log \pi_\theta(a_t \mid s_t) \big(G_t - b(s_t)\big) \right]$$
  where $\mathbb{E}[\nabla_\theta \log \pi_\theta(a|s) \cdot b(s)] = 0$, so any state-dependent baseline $b(s)$ leaves the gradient **unbiased** while slashing variance!
- **PPO-Clip Objective:**
  $$L^{\text{CLIP}}(\theta) = \mathbb{E}_t \left[ \min\big(r_t(\theta)\hat{A}_t,\; \text{clip}(r_t(\theta), 1-\varepsilon, 1+\varepsilon)\hat{A}_t\big) \right]$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why subtracting the average score (baseline) helps a player learn faster, and why PPO uses a "speed limit" (clipping) on how fast the policy can change.
2. **Interview version:** *"State the Policy Gradient Theorem, explain why a baseline reduces variance without adding bias, and explain how PPO + KL penalty enable RLHF."*

---

## 9. 🏆 Boss Fight: The PPO & RLHF Objective

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

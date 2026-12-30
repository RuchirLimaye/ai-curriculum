# 01 - Reinforcement Learning (Optional Specialization) — Notes

## 1. Problem Statement
Learn sequential decision-making policies maximizing cumulative discounted return under environment dynamics.

## 2. Prerequisites
[02-mathematics-for-ai/04-probability-theory](../../02-mathematics-for-ai/04-probability-theory/README.md), [04-deep-learning/03-optimization-and-training](../../04-deep-learning/03-optimization-and-training/README.md)

## 3. Intuitive Explanation
An MDP $(S, A, P, R, \gamma)$ formalizes state transitions and rewards. Q-learning learns optimal action-values off-policy via Temporal Difference updates; PPO stabilizes policy gradients with a clipped surrogate objective.

## 4. Formal Definition
- **Bellman Optimality:** $Q^*(s,a) = R(s,a) + \gamma \sum_{s'} P(s'\mid s,a)\max_{a'} Q^*(s',a')$.
- **TD Q-Update:** $Q(s,a) \leftarrow Q(s,a) + \alpha [r + \gamma \max_{a'} Q(s',a') - Q(s,a)]$.
- **PPO Clip:** $\min(r_t(\theta)\hat{A}_t,\ \operatorname{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)$.

## 5. Mathematical Derivation
Bootstrapping replaces full Monte Carlo return $G_t$ with $r + \gamma \max Q(s', a')$, enabling online per-step updates.

## 6. Worked Examples
At $Q(s,a)=0, r=1, \max Q(s')=2, \gamma=0.9, \alpha=0.5$: $Q_{\text{new}} = 0 + 0.5(1 + 1.8 - 0) = 1.4$.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
RLHF/GRPO post-training for LLMs, robotics control, dynamic pricing/routing.

## 9. Limitations & Failure Modes
Reward hacking (exploiting misspecified rewards) and high sample complexity.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Sutton & Barto, *Reinforcement Learning: An Introduction*; Schulman et al. (2017), *PPO*.

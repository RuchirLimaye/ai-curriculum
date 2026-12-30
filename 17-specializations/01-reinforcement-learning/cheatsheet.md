# 01 - Reinforcement Learning (Optional Specialization) — Cheatsheet

- **Bellman Optimality:** $Q^*(s,a) = R(s,a) + \gamma \sum_{s'} P(s'\mid s,a)\max_{a'} Q^*(s',a')$.
- **TD Q-Update:** $Q(s,a) \leftarrow Q(s,a) + \alpha [r + \gamma \max_{a'} Q(s',a') - Q(s,a)]$.
- **PPO Clip:** $\min(r_t(\theta)\hat{A}_t,\ \operatorname{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_t)$.

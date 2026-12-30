# Boss Fight: The Tabular Q-Learning Agent

**Goal:** Implement `train_tabular_q(env, episodes)` in [starter.py](starter.py) so that greedy rollout after training reaches the CliffWalking goal in `<= 15` steps.

## PACE Plan
1. **Plan:** Maintain `Q` of shape `(n_states, n_actions)` initialized to zeros.
2. **Analyze:** Use $\varepsilon$-greedy exploration during training and Bellman optimality target `r + gamma * max(Q[ns])`.
3. **Construct:** Complete `train_tabular_q` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Greedy policy reaches goal in `<= 15` steps (25 XP)
- Proper terminal target handling (`0` future value on `done`) (15 XP)

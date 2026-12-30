# Boss Fight: Arcade A7 — CartPole DQN Agent

**Goal:** Implement `train_cartpole_agent(env, episodes)` in [starter.py](starter.py) returning a callable `policy_fn(state) -> int` that averages **>= 120 steps** over 5 evaluation episodes.

## PACE Plan
1. **Plan:** Combine `QNet`, `target_net`, and `ReplayBuffer`.
2. **Analyze:** Sync `target_net` every 10 episodes and decay `eps` from `1.0` to `0.05`.
3. **Construct:** Complete `train_cartpole_agent` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Mean eval return >= 120 over 5 episodes (25 XP)
- Uses Replay Buffer + Target Network (15 XP)

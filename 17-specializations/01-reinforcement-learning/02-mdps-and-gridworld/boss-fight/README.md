# Boss Fight: The GridWorld Trajectory Simulator

**Goal:** Implement `compute_returns_per_step(rewards, gamma)` in [starter.py](starter.py) returning `[G_0, G_1, ..., G_{T-1}]` in $O(T)$ time using the recursive identity $G_t = r_t + \gamma G_{t+1}$.

## PACE Plan
1. **Plan:** Iterate backwards from `T - 1` down to `0`.
2. **Analyze:** Maintain running `g = r_t + gamma * g`.
3. **Construct:** Complete `compute_returns_per_step` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Exact `G_t` at every timestep (25 XP)
- $O(T)$ single-pass backward scan (15 XP)

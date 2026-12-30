# Boss Fight: The PPO & RLHF Objective

**Goal:** Implement `ppo_objective(ratios, advantages, eps_clip)` in [starter.py](starter.py) returning the scalar **clipped surrogate objective** $\mathbb{E}[\min(r A, \text{clip}(r, 1-\varepsilon, 1+\varepsilon) A)]$.

## PACE Plan
1. **Plan:** Compute `unclipped = ratios * advantages` and `clipped = np.clip(ratios, 1 - eps_clip, 1 + eps_clip) * advantages`.
2. **Analyze:** Take elementwise `np.minimum(unclipped, clipped)` and return its mean.
3. **Construct:** Complete `ppo_objective` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Exact clipped surrogate for both `A > 0` and `A < 0` (25 XP)
- Vectorized NumPy implementation (15 XP)

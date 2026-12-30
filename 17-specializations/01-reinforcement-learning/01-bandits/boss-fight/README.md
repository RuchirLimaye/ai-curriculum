# Boss Fight: The Adaptive Bandit Agent

**Goal:** Implement `solve_bandit(pull_fn, n_arms, steps)` in [starter.py](starter.py) so your agent achieves average reward within `0.15` of the best arm over 500 steps.

## PACE Plan
1. **Plan:** Pull each arm once, then select via UCB1 or decaying $\varepsilon$-greedy.
2. **Analyze:** Update `Q[a] += (r - Q[a]) / N[a]` incrementally.
3. **Construct:** Complete `solve_bandit` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Average reward within `0.15` of optimal arm mean (25 XP)
- Pulls every arm at least once (15 XP)

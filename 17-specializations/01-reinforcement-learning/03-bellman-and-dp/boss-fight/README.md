# Boss Fight: The Windy Grid Solver

**Goal:** Implement `solve_mdp(P, R, gamma)` in [starter.py](starter.py) returning `(V_star, pi_star)` for any tabular MDP `(P, R)` with `gamma < 1`.

## PACE Plan
1. **Plan:** Initialize `V = np.zeros(n_states)` and apply Bellman optimality backups.
2. **Analyze:** Stop when `max(abs(V_new - V)) < 1e-6`, then take `argmax_a Q(s, a)`.
3. **Construct:** Complete `solve_mdp` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Converges to exact `V*` within `1e-4` (25 XP)
- Extracts optimal policy `pi*` (15 XP)

# Boss Fight: Arcade A6 — Smooth Latent Walk Generator

**Goal:** Implement `latent_interpolation(decoder_fn, z_start, z_end, steps)` in [starter.py](starter.py) to linearly interpolate `steps` points between `z_start` and `z_end` and decode each into an output array of shape `(steps, D)`.

## PACE Plan
1. **Plan:** Generate `alphas = np.linspace(0, 1, steps)`.
2. **Analyze:** Compute `z_t = (1 - a) * z_start + a * z_end`.
3. **Construct:** Complete `latent_interpolation` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Endpoints match `decoder_fn(z_start)` and `decoder_fn(z_end)` (20 XP)
- Smooth intermediate steps of exact shape `(steps, D)` (20 XP)

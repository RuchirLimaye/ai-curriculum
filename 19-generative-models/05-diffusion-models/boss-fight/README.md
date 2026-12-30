# Boss Fight: The 2D DDPM Denoiser

**Goal:** Implement `forward_and_reverse_check(x0, t, alpha_bars, betas, alphas, eps)` in [starter.py](starter.py) to noise `x0` to step `t` and perform one exact reverse step (at `t=0`, recovering `x0`!).

## PACE Plan
1. **Plan:** Compute `x_t = sqrt(ab_t) * x0 + sqrt(1 - ab_t) * eps`.
2. **Analyze:** Apply the DDPM reverse mean formula using `eps`.
3. **Construct:** Complete `forward_and_reverse_check` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Exact forward jump `x_t` (20 XP)
- Exact reverse mean step recovering `x0` at `t=0` (20 XP)

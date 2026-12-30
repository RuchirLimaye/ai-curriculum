# Boss Fight: The Canyon Navigator (Rosenbrock Valley)

**Goal:** Find the minimum $(1, 1)$ of the famous non-convex Rosenbrock banana valley:
$$f(x, y) = (1 - x)^2 + 100(y - x^2)^2$$
starting from $(-1.2, 1.0)$.

## PACE Plan
1. **Plan:** Notice the valley is curved and has curvature $\sim 100\times$ steeper across the walls than along the floor.
2. **Analyze:** Run vanilla SGD vs. Momentum/Adam and see why fixed-LR vanilla SGD struggles.
3. **Construct:** Complete `minimize_rosenbrock` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Correctness: final point within `1e-2` of `(1.0, 1.0)` (20 XP)
- Step efficiency & no NaNs (10 XP)
- Journal note comparing SGD vs. Adam on Rosenbrock (10 XP)

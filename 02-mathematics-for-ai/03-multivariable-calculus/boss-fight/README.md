# Boss Fight: The Saddle Hunter

**Goal:** Given a scalar function $f(x, y)$ and a list of candidate points, write `analyze_critical_points(f, candidates)` that:
1. Checks whether each candidate is actually a critical point ($\|\nabla f(x, y)\|_2 < 10^{-4}$). If not, label it `"non-critical"`.
2. Otherwise, computes the Hessian eigenvalues and classifies it as `"minimum"`, `"maximum"`, or `"saddle"`.

## PACE Plan
1. **Plan:** Reuse central finite differences for $\nabla f$ and the Hessian $H$.
2. **Analyze:** Why must you check $\|\nabla f\| \approx 0$ *before* trusting Hessian eigenvalues?
3. **Construct:** Complete `analyze_critical_points` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Rejects non-critical points even if Hessian is positive definite (15 XP)
- Correctly classifies minima, maxima, and saddles (15 XP)
- Short note on why high-dimensional neural nets have far more saddle points than local minima (10 XP)

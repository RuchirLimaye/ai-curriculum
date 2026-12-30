# Boss Fight: The 2D Density Sampler

**Goal:** Implement `fit_and_sample(X, k, n_samples)` in [starter.py](starter.py) to fit a `k`-component GMM on `X` and return `(log_likelihood, samples)`.

## PACE Plan
1. **Plan:** Fit mixture weights, means, and diagonal variances via EM.
2. **Analyze:** Clamp variances (`>= 1e-4`) to prevent singularity collapse.
3. **Construct:** Complete `fit_and_sample` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Returns finite log-likelihood and `(n_samples, 2)` array (20 XP)
- Sample mean within `0.6` of data mean (10 XP)
- Multi-modal spread matches data variance (10 XP)

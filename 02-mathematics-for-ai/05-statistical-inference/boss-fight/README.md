# Boss Fight: The A/B Test Judge

**Goal:** Build an A/B test analyzer `ab_test_decision(control, treatment, alpha=0.05)` that computes:
1. Welch's $t$-statistic between `treatment` and `control`
2. Two-sided permutation $p$-value (using `n_perm=2000` shuffles)
3. `reject_h0` boolean (`p_value < alpha`)

## PACE Plan
1. **Plan:** Pool `control` and `treatment` under the null hypothesis $H_0$: no difference between groups.
2. **Analyze:** Shuffle pooled samples, split into two groups of the same sizes, and count how often $|t_{\text{perm}}| \ge |t_{\text{obs}}|$.
3. **Construct:** Complete `ab_test_decision` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Rejects $H_0$ when treatment has a real lift (15 XP)
- Does NOT reject $H_0$ on pure noise (15 XP)
- Short note on why multiple testing ($p$-hacking) inflates false positives (10 XP)

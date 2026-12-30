# Boss Fight: The Distribution Matcher (Forward vs. Reverse KL)

**Goal:** Optimize a 4-bin probability distribution $Q = \text{softmax}(\theta)$ to approximate a bimodal target $P = [0.45, 0.05, 0.05, 0.45]$ by minimizing:
- **Forward KL:** $D_{KL}(P \| Q)$
- **Reverse KL:** $D_{KL}(Q \| P)$

Observe how both converge to $Q \approx P$ when $Q$ is flexible, and implement `fit_kl_distribution(p_target, mode, steps, lr)` so that $D_{KL} < 10^{-3}$ for both modes.

## PACE Plan
1. **Plan:** Parameterize $Q = \text{softmax}(\theta)$ starting from $\theta_0 = [0, 0, 0, 0]$ (or slightly asymmetric `[0.5, 0, 0, -0.5]`).
2. **Analyze:** Compute gradients of Forward KL vs. Reverse KL with respect to $\theta$ (or use central finite differences).
3. **Construct:** Complete `fit_kl_distribution` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Forward KL achieves $D_{KL}(P \| Q) < 10^{-3}$ (15 XP)
- Reverse KL achieves $D_{KL}(Q \| P) < 10^{-3}$ (15 XP)
- Short note explaining mode-covering ($P\|Q$) vs. mode-seeking ($Q\|P$) when $Q$ is a unimodal Gaussian (10 XP)

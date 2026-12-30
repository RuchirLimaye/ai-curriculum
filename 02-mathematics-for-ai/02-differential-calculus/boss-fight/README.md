# Boss Fight: The Autograd Chain

**Goal:** Implement the analytical forward and backward pass (using the chain rule) for a 3-stage scalar neural network:
$$L = \frac{1}{2}\big(\sigma(w_3 \tanh(w_2 x + b_2) + b_3) - y_{\text{true}}\big)^2$$
so that your gradients match central finite differences to `1e-6`.

## PACE Plan
1. **Plan:** Break the computation into small intermediate variables: $z_2, a_2, z_3, \hat{y}, L$.
2. **Analyze:** Write the local derivative for each node ($\frac{d}{dz}\tanh(z) = 1 - \tanh^2(z)$ and $\sigma'(z) = \sigma(z)(1-\sigma(z))$).
3. **Construct:** Complete `three_stage_chain` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Forward loss exact (10 XP)
- All 4 gradients (`dw2`, `db2`, `dw3`, `db3`) match finite differences within `1e-6` (20 XP)
- Short explanation of why `tanh` also suffers from vanishing gradients at large $|z|$ (10 XP)

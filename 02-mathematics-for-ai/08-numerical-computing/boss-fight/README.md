# Boss Fight: The Precision Rescue

**Goal:** Rescue two classic floating-point disasters:
1. `stable_log_softmax(logits)`: compute $\log(\text{softmax}(z))_i = z_i - \text{log\_sum\_exp}(z)$ without ever overflowing or taking $\log(0)$ even when `logits = [1e4, 1e4 - 1, 1e4 - 50]`.
2. `solve_regularized(A, b, reg)`: solve an ill-conditioned linear system $Ax = b$ using Tikhonov/Ridge regularization $(A^T A + \text{reg}\cdot I)x = A^T b$ so the solution stays bounded and accurate even when $\kappa(A) > 10^{10}$.

## PACE Plan
1. **Plan:** Never compute `np.log(stable_softmax(x))`—subtract `log_sum_exp(x)` directly from `x`!
2. **Analyze:** Why does adding $\text{reg}\cdot I$ to $A^T A$ cap the condition number?
3. **Construct:** Complete `stable_log_softmax` and `solve_regularized` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- `stable_log_softmax` finite and exact on `1e4`-scale logits (20 XP)
- `solve_regularized` keeps error bounded on an ill-conditioned system with noisy `b` (15 XP)
- Short note on float16/bfloat16 overflow risks in Transformer training (5 XP)

# Boss Fight: Memory-Budgeted Gradient Accumulation Trainer

**Goal:** Implement `train_with_accumulation()` in PyTorch using micro-batch gradient accumulation (`accum_steps=4`) + `clip_grad_norm_` so that the final MSE loss on a synthetic regression task drops **below 0.05**.

## PACE Plan
1. **Plan:** Split each batch into `accum_steps` micro-batches.
2. **Analyze:** Divide each micro-batch loss by `accum_steps` before `.backward()`, clip grads, then `opt.step()` and `opt.zero_grad()`.
3. **Construct:** Implement `train_with_accumulation` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Final MSE < 0.05 (20 XP)
- Uses micro-batch gradient accumulation + `clip_grad_norm_` (10 XP)
- Journal reflection on why dividing loss by `K` is mandatory (10 XP)

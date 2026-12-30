# Boss Fight: Multi-Rank DDP Simulator

**Goal:** Implement `ddp_train_step()` that splits a batch across `num_ranks=4` model replicas, computes local gradients, all-reduces (averages) them, and applies one optimizer step so all 4 replicas remain identical and match a single-GPU full-batch step.

## PACE Plan
1. **Plan:** Broadcast initial `state_dict()` to all replicas.
2. **Analyze:** Run forward/backward on each shard, average `.grad` across ranks, then step.
3. **Construct:** Implement `ddp_train_step` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- All 4 replicas stay bitwise/numerically identical after stepping (20 XP)
- Matches single-GPU full-batch parameter update to `1e-6` (10 XP)
- Journal reflection on ZeRO-3 communication vs memory trade-off (10 XP)

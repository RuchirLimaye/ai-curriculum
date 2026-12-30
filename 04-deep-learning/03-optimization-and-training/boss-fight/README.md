# Boss Fight: Deep 12-Layer Stabilization

**Goal:** Build and train a **12-layer** PyTorch MLP on `make_classification` (or `make_moons`) that reaches **≥ 90% test accuracy** in ≤ 100 epochs by combining **He/Xavier init + LayerNorm/BatchNorm + AdamW**.

## PACE Plan
1. **Plan:** Construct a 12-layer residual or norm-stabilized MLP.
2. **Analyze:** Notice a naive 12-layer Sigmoid/Tanh net without norm stalls near 50% accuracy.
3. **Construct:** Implement `train_deep_stabilized_net` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Test accuracy ≥ 90% on a 12-layer network (20 XP)
- Uses normalization + AdamW / He init (10 XP)
- Journal reflection on why LayerNorm/Residuals fix gradient flow (10 XP)

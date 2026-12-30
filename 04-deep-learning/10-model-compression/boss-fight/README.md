# Boss Fight: Per-Channel INT8 Quantized Linear

**Goal:** Implement `per_channel_int8_quantize(w)` (one scale per output row) and show that on a weight matrix containing an extreme outlier in row 0, per-channel quantization achieves **< 10% of the MSE** of per-tensor quantization.

## PACE Plan
1. **Plan:** Compute `max_abs` along `axis=1, keepdims=True` so each output channel gets its own scale.
2. **Analyze:** Notice per-tensor quantization lets 1 outlier row ruin the precision of all other rows.
3. **Construct:** Implement `per_channel_int8_quantize` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Per-channel MSE is < 10% of per-tensor MSE on outlier matrix (20 XP)
- Returns `int8` quantized tensor + per-row scales (10 XP)
- Journal reflection on SmoothQuant / AWQ outlier handling (10 XP)

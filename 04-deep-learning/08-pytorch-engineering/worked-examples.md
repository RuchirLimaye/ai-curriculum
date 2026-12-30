# 08 - PyTorch Engineering — Worked Examples

## Gradient Accumulation
Target batch size = 64, GPU fits micro-batch 8 across 2 GPUs -> `accum_steps = 64 / (8 * 2) = 4`. Divide each micro-batch loss by `4` before `.backward()`.

# 06 - Attention Mechanisms — Worked Examples

## Causal Self-Attention
With $Q=K=[[1,0],[0,1]]$, $V=[[10,0],[0,20]]$, token 0 masks out token 1, so attention weights are `[1.0, 0.0]` and output[0] = `[10.0, 0.0]`.

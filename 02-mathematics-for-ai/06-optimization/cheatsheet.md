# 06 - Optimization — Cheatsheet

- **GD:** $\theta \leftarrow \theta - \eta \nabla f(\theta)$ (requires $\eta \le 1/L$ for $L$-smooth $f$)
- **Momentum:** $v \leftarrow \beta v + g,\ \theta \leftarrow \theta - \eta v$
- **AdamW:** Decoupled decay $(1-\eta\lambda)\theta - \eta \hat{m}/(\sqrt{\hat{v}}+\epsilon)$
- **Warmup + Cosine:** Linear warmup prevents early Adam variance spikes; cosine smoothly anneals LR

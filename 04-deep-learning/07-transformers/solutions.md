# 07 - Transformers — Solutions

1. SwiGLU computes $(\text{SiLU}(xW_1) \odot (xW_3)) W_2$ (gate + up + down projections).
2. Pre-LN keeps an unscaled residual path from the first layer to the final loss.

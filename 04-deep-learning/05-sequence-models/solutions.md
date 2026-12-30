# 05 - Sequence Models — Solutions

1. RNNs require $O(T)$ sequential steps (slow training) and compress all history into a fixed-size vector $h_t$.
2. Clipping rescales oversized gradients, whereas vanishing gradients carry near-zero signal that cannot be amplified without amplifying noise.

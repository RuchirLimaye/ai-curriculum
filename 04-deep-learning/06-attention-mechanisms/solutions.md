# 06 - Attention Mechanisms — Solutions

1. Every query attends to all $T$ keys, forming a $T\times T$ score matrix. FlashAttention tiles $Q,K,V$ in SRAM so the $T\times T$ matrix is never materialized in HBM.
2. Dot-product variance grows as $d_k$; dividing by $\sqrt{d_k}$ keeps variance at $1$ so softmax does not saturate.

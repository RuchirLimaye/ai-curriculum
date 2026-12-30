# 07 - Transformers — Worked Examples

## Parameter Count
For $d_{\text{model}}=768, d_{\text{ff}}=3072$: Attention ($Q,K,V,O$) $= 4 \times 768^2 = 2,359,296$; FFN $= 2 \times 768 \times 3072 = 4,718,592$; Total $= 7,077,888$ params/block.

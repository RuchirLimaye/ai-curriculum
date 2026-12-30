# 05 - Segmentation & Tracking — Worked Examples

## 1D Kalman Update
Prior $(p=10, v=2, \text{var}=1, q=0.1, r=1.0)$ predicts $p_{\text{pred}}=12, \text{var}_{\text{pred}}=1.1$. Gain $K = 1.1/(1.1+1.0) = 0.5238$. With $z=12.4$, $p_{\text{upd}} = 12 + 0.5238(0.4) = 12.2095$.

# 04 - Object Detection — Cheatsheet

- **IoU:** $|A\cap B| / |A\cup B|$
- **Focal Loss:** $-\alpha_t(1-p_t)^\gamma \log(p_t)$ down-weights easy negatives
- **NMS:** Greedy per-class IoU suppression (not needed for DETR)

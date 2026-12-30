# 04 - Object Detection — Solutions

1. Greedy NMS hard-deletes valid adjacent objects whose IoU exceeds $\tau_{\text{nms}}$; Soft-NMS decays their confidence score instead.
2. Intersection $= 5\times 5 = 25$, Union $= 100 + 100 - 25 = 175 \implies \text{IoU} = 25/175 = 1/7 \approx 0.1429$.

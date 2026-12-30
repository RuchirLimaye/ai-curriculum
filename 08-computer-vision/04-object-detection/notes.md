# 04 - Object Detection — Notes

## 1. Problem Statement
Localize and classify multiple objects per frame accurately and handle class imbalance and duplicate predictions.

## 2. Prerequisites
[03-deep-learning-for-vision](../03-deep-learning-for-vision/README.md)

## 3. Intuitive Explanation
Two-stage detectors (Faster R-CNN) propose regions then classify; one-stage anchor-free detectors (YOLOv8/11) predict directly on feature grids; DETR uses transformer queries + Hungarian matching (NMS-free). Focal loss down-weights easy background negatives.

## 4. Formal Definition
- **IoU:** $\text{IoU}(A,B) = \frac{|A \cap B|}{|A \cup B|}$.
- **Focal Loss:** $\text{FL}(p_t) = -\alpha_t (1 - p_t)^\gamma \log(p_t)$.

## 5. Mathematical Derivation
When $p_t = 0.99$ (easy background) and $\gamma = 2$, $(1 - 0.99)^2 = 10^{-4}$, down-weighting easy negatives by $10{,}000\times$.

### Detailed Mechanics
1. **Anchor-Based vs. Anchor-Free:** Anchor-free detectors (YOLOv8/11, FCOS) predict box center offsets and distances `(l, t, r, b)` directly per grid cell, eliminating anchor-box hyperparameter tuning.
2. **DETR:** Uses bipartite Hungarian matching during training, removing hand-crafted NMS entirely.

## 6. Worked Examples
Boxes $[0,0,10,10]$ and $[5,0,15,10]$ have intersection $5\times 10 = 50$, union $100+100-50 = 150$, $\text{IoU} = 1/3$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Real-time defect/safety detection (YOLO), NMS/Soft-NMS post-processing, anchor-free vs DETR trade-offs.

## 9. Limitations & Failure Modes
Greedy NMS suppresses valid overlapping objects in crowded scenes (use Soft-NMS or DETR).

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Lin et al. (2017), *Focal Loss for Dense Object Detection*; Carion et al. (2020), *DETR*.

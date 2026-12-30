# Quest 04: Object Detection (IoU, NMS, Focal Loss, YOLO vs. Faster R-CNN vs. DETR)

> **Chapter:** Computer Vision · **XP:** 120 · **Time:** ~4 hours  
> **Prerequisites:** `08-computer-vision/03-deep-learning-for-vision`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §3, [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why Does a Raw Detector Predict 47 Boxes for 1 Car?

A single-stage detector like YOLO evaluates thousands of grid cells in parallel. When a car sits across 20 cells, **many cells fire at once**. Without **IoU (Intersection over Union)** and **NMS (Non-Maximum Suppression)**, your output looks like confetti; without **Focal Loss**, 10,000 easy background cells drown out the 3 real objects!

---

## 2. 🏗️ Detector Families

| Family | Examples | How It Works | Tradeoff |
|---|---|---|---|
| **Two-Stage** | Faster R-CNN | RPN proposes regions $\to$ RoIAlign + classifier/regressor | High accuracy, slower |
| **Single-Stage** | YOLO (v5/v8/v11) | Dense grid predicts boxes + classes in 1 forward pass | Real-time speed (edge/video) |
| **Transformer** | DETR | Hungarian bipartite matching with object queries | No NMS needed, heavier training |

### Core Math
- **IoU:** $\text{IoU}(A, B) = \frac{\text{Area}(A \cap B)}{\text{Area}(A \cup B)} \in [0, 1]$.
- **NMS:** Sort boxes by confidence descending; keep the top box, suppress all remaining boxes with $\text{IoU} > \tau_{\text{nms}}$, repeat.
- **Focal Loss:** Down-weights easy background examples with $(1 - p_t)^\gamma$:
  $$\text{FL}(p_t) = -\alpha_t (1 - p_t)^\gamma \log(p_t)$$
  When $\gamma = 2$ and $p_t = 0.9$, $(1 - 0.9)^2 = 0.01$—easy negatives contribute **100× less** loss!

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `compute_iou(box_a, box_b)`: Exact `[x1, y1, x2, y2]` IoU.
- `nms(boxes, scores, iou_threshold)`: Greedy Non-Maximum Suppression returning kept indices.
- `focal_loss(probs, targets, alpha=0.25, gamma=2.0)`: Binary Focal Loss vs. standard BCE.

---

## 4. 💥 Break It!

1. **Set `iou_threshold = 0.05` in NMS:** Two people standing side-by-side slightly overlap. Why does one person disappear?
2. **Set `gamma = 0` in Focal Loss:** What loss function does Focal Loss reduce to? (Standard weighted Cross-Entropy!)
3. **Skip Confidence Thresholding Before NMS:** Why does running NMS on 10,000 `0.001`-confidence boxes waste CPU/GPU time?

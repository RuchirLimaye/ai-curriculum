# Quest 07: Vision Evaluation (Precision-Recall, AP@0.5, mAP & Tracking Metrics)

> **Chapter:** Computer Vision · **XP:** 120 · **Time:** ~3.5 hours  
> **Prerequisites:** `08-computer-vision/04-object-detection`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §10, [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why "99% Accuracy" Is Useless—and Sometimes Even `mAP@0.5` Lies

In object detection, there is no simple "accuracy" because a model can predict 0 boxes or 500 boxes per image. Instead, we match predictions to ground-truth boxes by **IoU**, sweep the confidence threshold to trace a **Precision-Recall curve**, and integrate its area (**AP**). Even then, a high `mAP@0.5` can hide sloppy localization or 0% recall on rare, safety-critical classes.

---

## 2. 📐 Core Evaluation Metrics

| Task | Metric | Formula / Definition | What It Catches |
|---|---|---|---|
| **Detection** | `AP@0.5` | Area under PR curve at $\text{IoU} \ge 0.50$ | Coarse object discovery |
| **Detection** | `mAP@0.5:0.95` | Mean AP over $\text{IoU} \in \{0.50, 0.55, \dots, 0.95\}$ | Tight bounding-box localization |
| **Segmentation** | `Dice` / `mIoU` | $\frac{2\text{TP}}{2\text{TP}+\text{FP}+\text{FN}}$ / $\frac{\text{TP}}{\text{TP}+\text{FP}+\text{FN}}$ | Boundary accuracy & class imbalance |
| **Tracking** | `MOTA` | $1 - \frac{\text{FN} + \text{FP} + \text{IDSW}}{\text{GT}}$ | Detection + ID switches |
| **Tracking** | `IDF1` / `HOTA` | Identity F1 / Higher-Order Tracking Accuracy | Long-term ID preservation |

### How AP@0.5 Is Computed
1. Sort all predicted boxes by **confidence descending**.
2. Greedily match each prediction to the highest-IoU unmatched ground-truth box of the same class.
3. If $\text{IoU} \ge 0.50$ and GT is unmatched $\to$ **TP** (mark GT matched); otherwise $\to$ **FP** (including duplicate boxes on an already-matched GT!).
4. Compute cumulative `Precision[i] = TP_cum / (TP_cum + FP_cum)` and `Recall[i] = TP_cum / N_GT`.
5. Make precision monotonically non-increasing from right to left ($p_{\text{interp}}(r) = \max_{\tilde{r} \ge r} p(\tilde{r})$) and integrate $\sum (r_{k+1} - r_k) p_{\text{interp}}(r_{k+1})$.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `compute_iou(box_a, box_b)`: Exact `[x1, y1, x2, y2]` IoU.
- `precision_recall_curve(pred_boxes, pred_scores, gt_boxes, iou_threshold=0.5)`: Greedy 1-to-1 matching & cumulative PR arrays.
- `compute_ap50(pred_boxes, pred_scores, gt_boxes, iou_threshold=0.5)`: All-point interpolated AP.

---

## 4. 💥 Break It!

1. **Predict Two Boxes for One Ground-Truth Object:** Why does the first box count as TP and the second count as FP?
2. **Allow Many-to-One Matching (Forget `matched_gt`):** How could a broken evaluator give `Recall > 1.0`?
3. **Report Only Macro `mAP` Across 10 Classes:** If 9 common classes score `0.95` and 1 safety-critical defect scores `0.00`, aggregate mAP is `0.855`—always inspect **per-class** and **per-size** AP!

# Quest 05: Segmentation & Multi-Object Tracking (U-Net, SAM, Kalman & ByteTrack)

> **Chapter:** Computer Vision · **XP:** 130 · **Time:** ~4 hours  
> **Prerequisites:** `08-computer-vision/04-object-detection`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §7 & Part 3 §6 (Dice/U-Net), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Boxes Aren't Enough—When You Need Every Pixel & Every ID

A bounding box around a curved busbar or a pedestrian in a crowd includes background clutter, and frame-by-frame detection forgets *who is who* the moment two people cross paths. **Segmentation** (U-Net, Mask R-CNN, SAM) assigns pixel-accurate masks using **Dice / mIoU**, while **Tracking-by-Detection** (Kalman Filter + Hungarian matching + ByteTrack) turns flickering detections into persistent trajectories.

---

## 2. 📐 Segmentation & Tracking Core Math

### Pixel-Level Segmentation
| Type | Output | Key Models |
|---|---|---|
| **Semantic** | Class ID per pixel | U-Net, DeepLabv3+, SegFormer |
| **Instance** | Separate mask per object | Mask R-CNN, YOLOv8-seg |
| **Promptable** | Mask from point/box prompt | SAM / SAM 2 |

- **U-Net Skip Connections:** Encoder captures global semantic context; decoder recovers spatial resolution; skip connections copy fine boundary details across.
- **Dice Coefficient (handles foreground/background imbalance):**
  $$\text{Dice}(P, G) = \frac{2|P \cap G|}{|P| + |G|} = \frac{2\text{TP}}{2\text{TP} + \text{FP} + \text{FN}} = \frac{2 \cdot \text{IoU}}{1 + \text{IoU}}$$
- **Mean IoU (mIoU):** Average of $\frac{\text{TP}_c}{\text{TP}_c + \text{FP}_c + \text{FN}_c}$ across classes.

### 1D Constant-Velocity Kalman Filter & ByteTrack
State $x = [p, v]^\top$, transition $F = \begin{bmatrix} 1 & \Delta t \\ 0 & 1 \end{bmatrix}$, observation $H = \begin{bmatrix} 1 & 0 \end{bmatrix}$:
- **Predict:** $\hat{x}_{k|k-1} = F x_{k-1|k-1}$, $\quad P_{k|k-1} = F P_{k-1|k-1} F^\top + Q$
- **Update:** $K_k = P_{k|k-1} H^\top (H P_{k|k-1} H^\top + R)^{-1}$, $\quad x_{k|k} = \hat{x}_{k|k-1} + K_k(z_k - H\hat{x}_{k|k-1})$
- **ByteTrack Two-Stage Association:** Match high-confidence boxes ($>0.6$) first; then match *unmatched* tracks against low-confidence boxes ($0.1\text{–}0.6$) to recover occluded objects.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `dice_score(pred_mask, gt_mask)`: Binary Dice overlap metric.
- `mean_iou(pred_mask, gt_mask, num_classes)`: Multi-class mIoU over present classes.
- `kalman_1d_predict_update(state, cov, measurement, dt, process_noise, meas_noise)`: Full 1D constant-velocity predict + update step.

---

## 4. 💥 Break It!

1. **Train Segmentation with Plain Cross-Entropy on a 1% Foreground Defect:** Why does predicting "all background" achieve 99% accuracy yet 0.00 Dice?
2. **Set `meas_noise` $R \to \infty$ in the Kalman Filter:** Why does the tracker ignore every new detection and drift blindly on its prior velocity?
3. **Drop All Detections Below `0.6` Confidence:** Watch an occluded person's track ID terminate and spawn a brand-new ID 5 frames later—this is why ByteTrack keeps low-score boxes for Stage 2.

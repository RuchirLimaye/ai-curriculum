# 05 - Segmentation & Multi-Object Tracking — Notes

## 1. Problem Statement
Segment pixel-level boundaries (Semantic/Instance/Panoptic/SAM) and maintain persistent track IDs across video frames.

## 2. Prerequisites
[04-object-detection](../04-object-detection/README.md)

## 3. Intuitive Explanation
Tracking-by-detection pairs a Kalman Filter (predicting object motion $x_t = F x_{t-1}$) with Hungarian assignment (matching predicted boxes to detections via IoU/appearance). ByteTrack recovers occluded objects by also matching low-confidence detections in a second pass.

## 4. Formal Definition
- **Kalman predict:** $\hat{x}_{k|k-1} = F x_{k-1|k-1}$, $P_{k|k-1} = F P_{k-1|k-1} F^\top + Q$.
- **Kalman update:** $K_k = P_{k|k-1} H^\top (H P_{k|k-1} H^\top + R)^{-1}$, $x_{k|k} = \hat{x}_{k|k-1} + K_k(z_k - H\hat{x}_{k|k-1})$.

## 5. Mathematical Derivation
In 1D constant-velocity tracking, $x=[p, v]^\top$, $F=\begin{pmatrix}1 & \Delta t\\ 0 & 1\end{pmatrix}$, so predicted position is $p + v\Delta t$.

### Detailed Mechanics
1. **ByteTrack Two-Stage Association:** Stage 1 matches high-score detections ($>0.6$) to active tracks. Stage 2 matches *remaining* occluded tracks to low-score detections ($0.1..0.6$), recovering partially occluded targets without adding false positives.
2. **DeepSORT:** Adds a cosine-distance ReID appearance embedding term to the assignment cost matrix.

## 6. Worked Examples
Object at $p=10, v=2$ with $\Delta t=1$ predicts $p=12$; noisy measurement $z=12.4$ with Kalman gain $K=0.5$ updates $p=12.2$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
People/vehicle counting, warehouse safety zones, SAM promptable segmentation, ByteTrack & DeepSORT.

## 9. Limitations & Failure Modes
ID switches occur under prolonged occlusion or crossing paths without ReID appearance features.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Zhang et al. (2022), *ByteTrack*; Kirillov et al. (2023), *Segment Anything (SAM)*.

# Lab 01 — Object Detection: IoU Geometry, Focal Loss & NMS Ablation

## Objectives
1. Compute bounding-box IoU across edge cases (identical, partial overlap, disjoint, zero-area).
2. Observe how Focal Loss ($\gamma=2$) suppresses easy background negatives ($p_t=0.99$) vs hard positives ($p_t=0.1$).
3. Run greedy NMS and inspect suppressed vs retained box indices.

## Steps
1. Run `python3 -m unittest discover -s tests`.
2. Run `python3 -m code.experiments` to verify `IoU((0,0,10,10), (5,0,15,10)) == 0.3333` and `nms` output.
3. Modify `iou_thresh` in `code/experiments.py` from `0.5` to `0.9` and observe when overlapping box `(1,0,11,10)` survives suppression.

# 01 - CV Fundamentals: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **BGR vs RGB:** Red and blue channels are swapped, shifting color distributions and silently dropping accuracy—especially on color-sensitive classes (traffic lights, defects, PPE vests).
2. **`HWC` vs `BCHW`:** Image libraries load `(Height, Width, Channels)` in `uint8` (`0..255`). PyTorch/ONNX models expect batched `(Batch, Channels, Height, Width)` in normalized `float32`.
3. **Letterboxing:** Preserves aspect ratio so objects aren't distorted; ground-truth bounding boxes must be scaled by `scale` and shifted by `(pad_x, pad_y)`.
4. **Train-only augmentation:** Augmenting val/test makes metrics non-deterministic and unrepresentative of real production inputs.
5. **Video/scene leakage:** Adjacent frames share near-identical backgrounds and lighting. Random splitting leaks scene memorization into validation, inflating val metrics while failing on new cameras/sites.
6. **Macro-F1:** A dummy model predicting `"OK"` always gets 96% accuracy. Macro-F1 averages F1 equally across all classes, immediately exposing 0% recall on `"defect"`.
7. **NMS:** Suppresses duplicate overlapping detections for the same object. Too low -> suppresses distinct nearby objects (false negatives); too high -> leaves duplicate boxes (false positives).
8. **End-to-end latency:** JPEG/PNG decoding, resizing, and NMS on CPU often take longer than GPU forward pass on small/medium models.
9. **Decompression bombs:** Check file byte size *and* decoded pixel limits (`Image.MAX_IMAGE_PIXELS` / header dimensions) before allocating full pixel buffers.
10. **ONNX vs TensorRT:** Export to **ONNX** for portable CPU/GPU inference across runtimes; compile to **TensorRT** (FP16/INT8) when targeting maximum throughput on a specific NVIDIA GPU model.

## Part B: Coding & Math
1. **IoU:** `Area(A)=100`, `Area(B)=100`, `Intersection=25`, `Union=175` -> `IoU = 25/175 = 1/7 ≈ 0.1429`.
2. **Letterbox:** `scale = min(100/200, 100/100) = 0.5`, `pad_x = 0`, `pad_y = (100 - 50)/2 = 25`. Box `(20, 10, 120, 90)` -> `(10.0, 30.0, 60.0, 70.0)`.
3–5. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Group leakage:** Frames from the same video clip were split across train and val; the detector memorized backgrounds. Group splits by `camera_id`/`site_id`/`video_id`.
2. **97% accuracy, 0% defect recall:** Severe class imbalance. Switch to **macro-F1** + per-class recall and inspect the confusion matrix.
3. **Red/blue swap:** `cv2.imread` returns BGR; add `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` before preprocessing.
4. **4 overlapping boxes:** NMS is missing or `iou_threshold` is set too high (e.g. `0.95`). Apply per-class NMS with `iou_threshold ~ 0.45–0.5`.
5. **400 KB -> 4 GB RAM:** Missing pixel-dimension cap (`MAX_IMAGE_PIXELS` / header check) before decoding compressed images.

## Part D: Design
- **Splits:** Group by `site_id` (sites 1–7 train, 8–9 val, 10 held-out test) so no camera background leaks.
- **Imbalance & hard negatives:** Track per-class PR curves and collect hard false positives (orange cones mistaken for vests).
- **Metrics & export:** Measure `mAP@0.5:0.95` and confusion matrix before exporting to ONNX/TensorRT; benchmark end-to-end FPS.
- **Privacy:** Blur detected faces before saving frames for active learning or drift logs.

## Part E: Quick quiz
1. `BGR`.
2. `(B, C, H, W)`.
3. `mIoU` (or Dice).
4. FiftyOne (or Roboflow / CVAT).
5. `ONNX`.

# 01 - CV Fundamentals: Worksheet

Setup: Python 3.12+ (CPU-only, no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. What happens if you train a model on RGB images from `PIL` and serve it in production using `cv2.imread` without color conversion?
2. Explain the difference between `(H, W, C)` `uint8` and `(B, C, H, W)` `float32` tensor layouts.
3. Why is **letterboxing** preferred over naive stretching for object detection, and what must happen to ground-truth bounding boxes?
4. Why must geometric/photometric augmentations be applied **only** to the training split?
5. Why is random train/val splitting dangerous for frames extracted from security or dashcam videos?
6. Why is **macro-F1** preferred over plain accuracy on an imbalanced defect-detection dataset (`96%` OK, `4%` defect)?
7. What does **Non-Maximum Suppression (NMS)** do, and what happens if its IoU threshold is too low vs. too high?
8. Why should you benchmark **end-to-end** latency (decode + preprocess + inference + NMS) instead of `model(tensor)` alone?
9. What is a **decompression bomb** on image upload endpoints, and how do you guard against it?
10. When do you export a PyTorch vision model to **ONNX** vs **TensorRT**?

## Part B: Coding & Math
1. **IoU math:** Compute the IoU of box `A = (0, 0, 10, 10)` and box `B = (5, 5, 15, 15)`.
2. **Letterbox math:** An image is `200×100` (`W×H`) and you letterbox it to `100×100`. What are `scale`, `pad_x`, `pad_y`, and the transformed coordinates of box `(20, 10, 120, 90)`?
3. Implement `compute_iou(a, b)` and `non_max_suppression(detections, iou_threshold=0.5)`.
4. Implement `macro_f1(y_true, y_pred, labels)` and verify it exposes a `90%`-accuracy dummy classifier that misses the minority class.
5. Implement `find_group_leakage(train_records, val_records)` returning `group_id`s present in both splits.

## Part C: Debug these
1. Your YOLO validation `mAP@0.5` is `0.94`, but in production on a new factory camera it drops to `0.41`. Inspection shows frames from the same 5-second video clip were randomly split between train and val. What happened?
2. Your classifier gets `97%` accuracy in training, yet misses `100%` of `"crack"` defects. Why didn't accuracy catch this?
3. Your FastAPI detection endpoint works on `PIL` test images, but when switched to `cv2.imread`, red stop-signs are misclassified as blue signs. Why?
4. An object detector outputs 4 overlapping boxes around a single person with scores `0.92, 0.89, 0.85, 0.81`. Which post-processing step is missing or misconfigured?
5. A user uploads a `400 KB` PNG that expands to `4 GB` of RAM when decoded. What security check is missing?

## Part D: Design
Design the data + evaluation pipeline for a PPE (helmet/vest) detector across 10 construction sites:
- Group-aware train/val/test split strategy
- Handling class imbalance & hard-negative mining
- Metrics & error analysis before exporting to ONNX/TensorRT
- Privacy protection for worker faces in stored/logged frames

## Part E: Quick quiz
1. Default channel order of OpenCV `cv2.imread`?
2. Tensor shape order expected by PyTorch `Conv2d` for a batch of images?
3. Metric for semantic segmentation overlap?
4. Name one tool for visual error analysis of object detections.
5. Which export format gives portable CPU/GPU inference without locking into NVIDIA TensorRT?

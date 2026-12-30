# 01 - CV Fundamentals: Cheatsheet

## Tensor & color conventions
- Disk/OpenCV: `(H, W, C)` `uint8`, OpenCV = **BGR** (`cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`).
- PyTorch/ONNX: `(B, C, H, W)` `float32`, **RGB**, normalized `(x / 255.0 - mean) / std`.

## Preprocessing & splits
- **Letterbox** for detection: keep aspect ratio, pad, and scale boxes `(x1, y1, x2, y2)` identically.
- **Augment train only**, never val/test.
- **Group split** by `scene_id` / `video_id` / `camera_id` to prevent background leakage.

## Metrics by task
- **Classification:** Accuracy + **macro-F1** + confusion matrix (catches class imbalance).
- **Detection:** `IoU = intersection / union`, `mAP@0.5`, `mAP@0.5:0.95`.
- **Segmentation:** `mIoU`, `Dice = 2 * |A ∩ B| / (|A| + |B|)`.

## Deployment checklist
- Validate image size/dimensions before decoding (decompression-bomb protection).
- Export PyTorch -> **ONNX** (portable) or **TensorRT** (FP16/INT8 on NVIDIA GPU).
- Benchmark decode + preprocess + model + NMS end-to-end (p50/p95 FPS), not model forward pass alone.

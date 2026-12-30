# 01 - Computer Vision Fundamentals & Tasks: Notes

> **Prerequisites:** [01-foundations/07-python-data-stack](../../01-foundations/05-python-scientific-computing/notes.md), [01-foundations/09-ml-dl-math](../../02-mathematics-for-ai/README.md), [06-apis-backend](../../09-apis-backend/README.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P04 - Vision Detection Service](../../12-projects/P04-vision-service/README.md) and [02-ocr-vlm-multimodal](../08-ocr-and-document-vision/notes.md)

## Contents
1. Images as tensors, color spaces & normalization
2. Resizing, letterboxing & bounding-box coordinate math
3. Data augmentation (and what not to do)
4. Backbones: CNNs, Vision Transformers & self-supervised models
5. Core vision tasks & model families
6. Metrics in depth: macro-F1, IoU, mAP, mIoU & Dice
7. Non-Maximum Suppression (NMS) & post-processing
8. Dataset splits, class imbalance & group leakage
9. Error analysis & explainability (Grad-CAM, FiftyOne)
10. Export & optimization (ONNX, TensorRT, FP16/INT8)
11. Serving bottlenecks, privacy & safety

---

## 1. Images as tensors, color spaces & normalization [Must]

An uncompressed image in memory is a 3D array of pixel intensities:
- **Disk / OpenCV / PIL:** `(Height, Width, Channels)` (`HWC`), `uint8` in `[0, 255]`.
- **PyTorch / ONNX:** `(Batch, Channels, Height, Width)` (`BCHW`), `float32`, scaled to `[0.0, 1.0]` and typically standardized with ImageNet channel statistics:

```python
# OpenCV loads BGR; PIL and PyTorch/timm expect RGB
import cv2
import numpy as np

bgr = cv2.imread("frame.jpg")                      # (H, W, 3) uint8 BGR
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)         # (H, W, 3) uint8 RGB
x = rgb.astype(np.float32) / 255.0                 # [0.0, 1.0]
mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
x = (x - mean) / std                               # channel-wise normalize
chw = np.transpose(x, (2, 0, 1))                   # (C, H, W)
batch = np.expand_dims(chw, axis=0)                # (1, C, H, W)
```

- **Why BGR vs RGB breaks silently:** Swapping Red and Blue doesn't raise a shape error—the tensor is still `(1, 3, H, W)`—so the model runs and outputs plausible-looking wrong predictions.
- **Grayscale & RGBA traps:** PNGs often have 4 channels (`RGBA`) and scans have 1 channel (`L`). Always coerce explicitly (`img.convert("RGB")` in PIL).

---

## 2. Resizing, letterboxing & bounding-box coordinate math [Must]

- **Classification:** Center-crop or resize to `(224, 224)` / `(384, 384)`. Slight aspect distortion is usually tolerable.
- **Detection / Segmentation / OCR:** Stretching a `1920×1080` frame into `640×640` squashes objects and hurts small-object recall. Use **letterboxing**:
  1. Compute uniform scale: $s = \min(\frac{W_{\text{dst}}}{W_{\text{src}}}, \frac{H_{\text{dst}}}{H_{\text{src}}})$.
  2. Resize image to $(\lfloor W_{\text{src}} \cdot s \rfloor, \lfloor H_{\text{src}} \cdot s \rfloor)$.
  3. Pad symmetrically with a neutral value (`114` gray) by $(\text{pad}_x, \text{pad}_y)$ to reach $(W_{\text{dst}}, H_{\text{dst}})$.
  4. Transform ground-truth boxes forward: $x' = x \cdot s + \text{pad}_x,\; y' = y \cdot s + \text{pad}_y$.
  5. At inference time, **invert** the transform on predicted boxes so coordinates map back to original image pixels: $x = \frac{x' - \text{pad}_x}{s}$, clamped to $[0, W_{\text{src}}]$.

---

## 3. Data augmentation [Must]
- **Rule 1:** Apply random augmentations **only** to the training split; validation and test must use deterministic preprocessing.
- **Rule 2:** Geometric transforms (horizontal flip, rotation, random crop, mosaic) must transform **bounding boxes and segmentation masks** in sync (libraries like `albumentations` handle this automatically via `bbox_params`).
- **Rule 3:** Don't apply label-invalidating augmentations (e.g., vertical flip on street signs or OCR text; aggressive hue jitter when sorting ripe vs unripe fruit or traffic lights).

---

## 4. Backbones: CNNs, Vision Transformers & DINOv2 [Must]

| Family | Examples | Inductive bias & strengths | Typical use |
|---|---|---|---|
| **Modern CNNs** | ResNet-50, ConvNeXt, EfficientNet | Local translation equivariance, fast at low/medium data, cheap on edge/CPU | Classification, detector backbones |
| **Vision Transformers** | ViT, Swin, Eva02 | Patch tokens + global self-attention; scales well on large datasets | High-accuracy classification, VLM vision encoders |
| **Self-supervised** | **DINOv2**, CLIP | Strong zero-shot features & dense patch representations without task labels | Image similarity, retrieval, anomaly detection |

- **Transfer learning:** Start from pretrained ImageNet/DINOv2 weights (`timm.create_model("convnext_small", pretrained=True, num_classes=K)`), freeze or use a lower learning rate on the backbone (`1e-4`), and train the new head (`1e-3`) first.

---

## 5. Core vision tasks & model families

| Task | Output representation | Leading models | Tools |
|---|---|---|---|
| **Classification** | Class probabilities `(K,)` | ConvNeXt, EfficientNet, ViT | `timm`, `torchvision` |
| **Object detection** | Boxes `(x1, y1, x2, y2)`, class, score | **YOLOv8/11** (fast, anchor-free), **RT-DETR** (transformer, NMS-free), Faster R-CNN | `ultralytics`, Detectron2 |
| **Semantic segmentation** | Per-pixel class ID `(H, W)` | SegFormer, U-Net, DeepLabV3+ | `segmentation-models-pytorch` |
| **Instance / promptable seg** | Per-object mask + box | **SAM / SAM2**, Mask R-CNN, YOLO-seg | `sam2`, `ultralytics` |
| **Tracking** | Persistent `track_id` across frames | ByteTrack, BoT-SORT | `supervision` |
| **Anomaly detection** | Anomaly map + score (train on normal only) | PatchCore, FastFlow | `anomalib` |

---

## 6. Metrics in depth: macro-F1, IoU, mAP, mIoU & Dice [Must]

### Classification
- **Accuracy** lies under class imbalance (97% `"ok"`, 3% `"defect"` -> dummy `"ok"` classifier gets 97% accuracy).
- **Macro-F1** averages F1 equally across all $K$ classes, exposing 0% recall on rare defects.

### Object Detection
- **IoU (Intersection over Union):**
  $$\text{IoU}(A, B) = \frac{\text{Area}(A \cap B)}{\text{Area}(A \cup B)} \in [0, 1]$$
- **Precision-Recall & AP:** Sort predictions by confidence descending; a prediction is a TP if $\text{IoU} \ge \tau$ with an unmatched ground-truth box of the same class. Plot Precision vs Recall -> area under curve = **AP** for that class.
- **`mAP@0.5`:** Mean AP across classes at $\text{IoU} \ge 0.5$ (forgiving of slightly loose boxes).
- **`mAP@0.5:0.95`:** Mean AP averaged over 10 IoU thresholds (`0.50, 0.55, ..., 0.95`)—rewards tight box localization.

### Segmentation
- **mIoU:** Mean IoU across pixel classes.
- **Dice coefficient:** $\frac{2 |A \cap B|}{|A| + |B|}$ (weights overlap heavily; standard in medical/defect segmentation).

---

## 7. Non-Maximum Suppression (NMS) & post-processing [Must]
Single-stage detectors (YOLO) emit thousands of candidate boxes per image. **Per-class greedy NMS:**
1. Discard boxes with `score < conf_threshold` (e.g., `0.25`).
2. Pick the highest-scoring remaining box $b^*$, add to output.
3. Suppress any remaining box of the **same class** with $\text{IoU}(b^*, b) > \tau_{\text{nms}}$ (e.g., `0.45–0.5`).
4. Repeat until empty.
- *Note:* Transformer detectors like **RT-DETR** use Hungarian matching during training and need **no NMS** at inference.

---

## 8. Dataset splits, class imbalance & group leakage [Must]
- **Group leakage trap:** Splitting video frames or burst photos randomly puts near-identical backgrounds in both train and val. Always group by `video_id`, `camera_id`, or `site_id` (`GroupShuffleSplit`).
- **Imbalance fixes:** Class-weighted cross-entropy / Focal Loss, oversampling rare classes, and **hard-negative mining** (explicitly collecting background objects that trigger false positives, e.g., orange traffic cones mistaken for safety vests).

---

## 9. Error analysis & explainability [Should]
Don't guess why `mAP` is `0.68`—categorize the top 50 validation errors:
- **Classification confusion:** Wrong class on tight box -> add confused class examples or stronger backbone.
- **Localization error:** Right class, `0.1 < IoU < 0.5` -> check box annotation tightness or letterbox scaling.
- **Missed small objects:** Increase input resolution (`640 -> 1280`) or tile high-res images (SAHI).
- **Tools:** **FiftyOne** (slice by confidence, IoU, lighting), **Grad-CAM** (verify classifier focuses on the defect, not a hospital/camera watermark!).

---

## 10. Export & optimization (ONNX, TensorRT, FP16/INT8) [Should]

```mermaid
flowchart LR
    PT[PyTorch .pt] -->|torch.onnx.export| ONNX[ONNX .onnx<br/>portable CPU/GPU]
    ONNX -->|trtexec --fp16| TRT[TensorRT .engine<br/>max NVIDIA FPS]
    ONNX -->|OpenVINO / CoreML| EDGE[CPU / Edge]
```

- **ONNX:** Export with `dynamic_axes={"images": {0: "batch"}}` so one model handles variable batch sizes. Verify numerical parity (`max_abs_diff < 1e-4`) against PyTorch on dummy inputs.
- **FP16 vs INT8:** `FP16` halves memory bandwidth with negligible accuracy drop; `INT8` needs a representative calibration dataset (`100–500` images) and an accuracy check.

---

## 11. Serving bottlenecks, privacy & safety [Must]
- **End-to-end latency:** Often dominated by JPEG/PNG decoding and CPU resizing/NMS rather than the GPU forward pass. Benchmark full pipeline `p50`/`p95` FPS.
- **Dynamic batching:** Triton Inference Server (or an async micro-batcher with a `5–15 ms` max wait) groups concurrent requests into one GPU batch.
- **Upload safety:** Enforce max file bytes **and** max decoded pixel count (`Image.MAX_IMAGE_PIXELS`) to block decompression bombs.
- **Privacy:** Blur/redact faces and license plates before storing frames for drift monitoring or active learning.
- *Hardware caveat:* GPU training, ONNX Runtime CUDA, and TensorRT benchmarks cannot run in this CPU-only environment; all core transforms, IoU, NMS, mAP/F1, and leakage checks are runnable in [mini-project/](mini-project/README.md).

---

## Checklist
- [ ] Explain `HWC` vs `BCHW`, `BGR` vs `RGB`, and forward/inverse letterbox box math
- [ ] Implement IoU, greedy NMS, `mAP@0.5` / `macro-F1`, and group-leakage checks
- [ ] Run error analysis (confusion matrix + top false positives/negatives) before tuning
- [ ] Export to ONNX and benchmark end-to-end FPS vs PyTorch (when GPU/ONNX runtime is available)
- [ ] Serve with upload-size/pixel limits and batching in [P04](../../12-projects/P04-vision-service/README.md)

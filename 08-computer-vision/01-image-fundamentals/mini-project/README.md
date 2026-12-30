# CV Fundamentals Mini-Project (CPU-Friendly)

**Module:** 05-vision / 01 CV Fundamentals | **Needs:** Python 3.12+ (CPU-only, zero external packages required; optional `pytest`, `ultralytics`, `onnxruntime` in `requirements.txt`)

## Goal
Implement and test the core vision engineering primitives before training or serving detectors: BGR/RGB & `HWC -> CHW` normalization, aspect-ratio-preserving `letterbox_box`, `IoU` and per-class `NMS`, `macro_f1` & confusion matrix, class imbalance reporting, and group-leakage detection.

## Files
| File | Purpose |
|---|---|
| `cv_lab/vision.py` | Tensor/color transforms, `letterbox_box`, `compute_iou`, `non_max_suppression`, `macro_f1`, `confusion_matrix`, `class_imbalance_report`, `find_group_leakage` |
| `cv_lab/__main__.py` | Runnable CLI demo (`python3 -m cv_lab demo`) |
| `tests/test_cv_lab.py` | 5 unit tests covering preprocessing, IoU/NMS, macro-F1, imbalance, and leakage |

## Run
```bash
cd 05-vision/01-cv-fundamentals/mini-project
python3 -m cv_lab demo
python3 -m unittest discover -s tests -v
```

## How it works

```mermaid
flowchart LR
    IMG[BGR HWC uint8] --> RGB[bgr_to_rgb + hwc_to_chw_normalized]
    BOX[Raw boxes] --> LB[letterbox_box]
    DET[Raw detections] --> NMS[Per-class NMS via IoU]
    SPL[Train / Val records] --> LEAK[find_group_leakage]
    EVAL[Predictions] --> F1[macro_f1 + confusion_matrix]
```

## Extensions
1. Add `max_image_pixels` validation to reject decompression bombs before decoding.
2. Benchmark PyTorch vs ONNX Runtime CPU latency on a small `torchvision` classifier when `onnxruntime` is installed.
3. Integrate these preprocessing and NMS helpers into [P04 - Vision Detection Service](../../../12-projects/P04-vision-service/README.md).

## GPU-only steps (not verified in this CPU environment)
- YOLO/PyTorch training, ONNX Runtime GPU execution, and TensorRT FP16/INT8 FPS benchmarking.

# 05 - Vision & Multimodal: Glossary

- **BCHW / HWC:** Tensor memory layouts: `(Batch, Channels, Height, Width)` for PyTorch/ONNX vs `(Height, Width, Channels)` for OpenCV/PIL.
- **BGR vs. RGB:** OpenCV loads images in Blue-Green-Red channel order; PIL, matplotlib, and PyTorch models expect Red-Green-Blue.
- **CER / WER:** Character Error Rate and Word Error Rate (Levenshtein edit distance divided by reference length) used to grade OCR accuracy.
- **CLIP / SigLIP:** Dual-encoder models mapping images and text into a shared embedding space for zero-shot classification and image-text search.
- **ColPali / ColQwen:** Multimodal retrieval models that embed whole PDF page images into patch vectors and score queries via **MaxSim**, bypassing brittle OCR.
- **Decompression bomb:** Small compressed image file that expands to gigabytes of RAM when decoded; blocked by capping file bytes and `MAX_IMAGE_PIXELS`.
- **Group leakage:** Splitting frames from the same video/camera/site across train and validation sets, inflating metrics via background memorization.
- **IoU (Intersection over Union):** Overlap ratio $|A \cap B| / |A \cup B|$ used by NMS and `mAP`.
- **Letterboxing:** Resizing an image while preserving aspect ratio and padding the remaining border, transforming bounding boxes with the same scale and pad offsets.
- **mAP@0.5 / mAP@0.5:0.95:** Mean Average Precision across classes at IoU `0.5` or averaged over `0.50..0.95`.
- **Macro-F1:** Unweighted mean of per-class F1 scores; exposes minority-class failures hidden by plain accuracy.
- **NMS (Non-Maximum Suppression):** Post-processing step that suppresses duplicate overlapping detections for the same class.
- **ONNX / TensorRT:** Portable model export format (ONNX) and NVIDIA GPU inference optimizer supporting FP16/INT8 calibration (TensorRT).

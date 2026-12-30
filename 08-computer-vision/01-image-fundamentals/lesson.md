# Quest 01: Image Fundamentals (Pixels, Tensor Layouts, Letterboxing, Histograms)

> **Chapter:** Computer Vision · **XP:** 100 · **Time:** ~2 hours  
> **Prerequisites:** `01-foundations`, `02-mathematics-for-ai`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §1, [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why Did Your Model Predict Garbage on a Blue Banana?

Your PyTorch detector was trained on **RGB** `(B, C, H, W)` tensors in `[0, 1]`. In production, OpenCV `cv2.imread` feeds it **BGR** `(H, W, C)` `uint8` `[0, 255]` arrays—and squashes a 16:9 camera frame into a square, distorting aspect ratios. Half of CV bugs are **layout, color-order, and resize bugs** before a single conv layer even runs!

---

## 2. 🧠 Core Concepts

- **Image as a Matrix:** Grayscale is $I \in \mathbb{R}^{H \times W}$; RGB is $I \in \mathbb{R}^{H \times W \times 3}$ (`HWC`).
- **Layout Conversion:** OpenCV/PIL use `HWC`; PyTorch/TensorRT use `NCHW` (`(B, C, H, W)`).
- **Color Conversion:** OpenCV reads `BGR`; most models expect `RGB`. Luminance grayscale:
  $$Y = 0.299 R + 0.587 G + 0.114 B$$
- **Letterbox Resizing:** Scale by $s = \min(H_t / H, W_t / W)$ to preserve aspect ratio, then pad borders (usually with gray `114`) to reach exact $(H_t, W_t)$ without geometric distortion.
- **Intensity Histogram:** Counts pixels per intensity bin to diagnose under/over-exposure.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `hwc_to_chw` / `chw_to_hwc` and `bgr_to_rgb`
- `rgb_to_grayscale(img)`
- `compute_letterbox_params(src_h, src_w, target_h, target_w)` and `letterbox_pad(img, target_h, target_w)`
- `intensity_histogram(gray, bins=256)`

---

## 4. 💥 Break It!

1. **Squash Instead of Letterbox:** Resize a `1920x1080` person into `640x640` without padding. Why do bounding boxes and aspect ratios distort?
2. **Forget `/ 255.0`:** Feed `uint8` `[0, 255]` into a model trained on `[0, 1]`. Why do activations saturate?
3. **Swap `H` and `W`:** Transpose `(H, W, C)` with `(2, 1, 0)` instead of `(2, 0, 1)`. What happens to the image?

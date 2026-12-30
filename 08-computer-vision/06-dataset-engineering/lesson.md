# Quest 06: Vision Dataset Engineering (Leakage, Tiling & Hard Negatives)

> **Chapter:** Computer Vision · **XP:** 100 · **Time:** ~3 hours  
> **Prerequisites:** `08-computer-vision/01-image-fundamentals`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` Part 3 §1.2 & §6 (Augmentation, Dataset Bias), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why Did Your 99% Validation mAP Crash to 52% on Site?

Your model aced the validation set, yet in production it fires false alarms on shadows and misses tiny defects. The culprit is almost never the architecture—it is **data leakage** (adjacent video frames split across train and val), **resolution loss** (shrinking a 4K image to $640\times 640$), or **background shortcuts** (dataset bias).

---

## 2. 🛠️ Engineering Principles

### 1. Group-Aware Splitting (Zero Leakage)
- **Invariant:** $\text{groups}(\text{train}) \cap \text{groups}(\text{val}) = \emptyset$.
- Never randomly shuffle frames from the same video, camera session, or inspection batch into both train and val—split by `video_id`, `site_id`, or `day`.

### 2. Data Augmentation Without Breaking Semantics
- **Geometric:** Random crop, scale, rotation, affine warp. *Watch out:* horizontal flips invert `"left arrow"` vs. `"right arrow"`!
- **Photometric:** Brightness, contrast, hue/saturation jitter. *Watch out:* aggressive hue shift can turn a red traffic light green!
- **Mixing (Mosaic / MixUp):** $\tilde{x} = \lambda x_1 + (1 - \lambda) x_2$, $\tilde{y} = \lambda y_1 + (1 - \lambda) y_2$ regularizes decision boundaries and forces multi-scale context.

### 3. Small-Object Tiling (SAHI) & Hard-Negative Mining
- **SAHI Tiling:** Slice 4K frames into overlapping $640\times 640$ tiles during training and inference so a 20 px defect stays 20 px instead of shrinking to 3 px.
- **Hard-Negative Mining:** Harvest frames where the deployed model produces high-confidence false positives, verify labels, and add them to training to slash false alarms.

---

## 3. 🔨 Lab & Code Walkthrough

Explore [notes.md](notes.md), [worked-examples.md](worked-examples.md), and `code/`:
- Audit a frame manifest for temporal/group leakage using `video_id`.
- Compute tile coordinates with overlap for high-resolution small-object inspection.
- Run `tests/test_module.py` to validate dataset split invariants.

---

## 4. 💥 Break It!

1. **Random 80/20 Frame Split on a 30 FPS Video:** Adjacent frames 33 ms apart land in train and val. Why does val loss look artificially tiny?
2. **Apply `HorizontalFlip(p=0.5)` to OCR or Directional Signs:** What happens to text readability and left/right class labels?
3. **Downscale a $3840\times 2160$ Image Directly to $640\times 640$:** A $12\times 12$ px crack becomes $2\times 3.5$ px—why does the backbone lose it before layer 3?

# 06 - Vision Dataset Engineering — Notes

## 1. Problem Statement
Curate leak-free, balanced, accurately annotated vision datasets that generalize across lighting, cameras, and domains.

## 2. Prerequisites
[01-image-fundamentals](../01-image-fundamentals/notes.md)

## 3. Intuitive Explanation
Splitting video frames randomly puts adjacent near-identical frames in train and val (group leakage), inflating validation mAP. Hard-negative mining targets background false positives.

## 4. Formal Definition
- **Group split invariant:** $\text{groups}(\text{train}) \cap \text{groups}(\text{val}) = \emptyset$.

## 5. Mathematical Derivation
If 100 frames come from 5 videos, splitting by `video_id` rather than `frame_id` prevents temporal leakage.

### Detailed Mechanics
1. **Hard-Negative Mining:** Collect frames where the deployed model produces high-confidence false positives, label them as background/correct class, and fine-tune to slash false-alarm rates.
2. **Small-Object Tiling (SAHI):** Slice 4K images into overlapping $640\times 640$ tiles during both training and inference so small defects keep high pixel resolution.

## 6. Worked Examples
MixUp creates $\tilde{x} = \lambda x_1 + (1-\lambda)x_2$, $\tilde{y} = \lambda y_1 + (1-\lambda)y_2$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
COCO/YOLO annotation QA, Mosaic/MixUp augmentation, small-object tiling, domain-shift audits.

## 9. Limitations & Failure Modes
Aggressive color/flip augmentations can invert class semantics (e.g. left/right arrows, traffic light colors).

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Ultralytics/Albumentations documentation; Zhang et al. (2018), *mixup*.

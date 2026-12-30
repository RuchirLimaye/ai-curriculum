# 07 - Vision Evaluation — Notes

## 1. Problem Statement
Evaluate classification, detection, segmentation, and tracking models with task-faithful metrics.

## 2. Prerequisites
[04-object-detection](../04-object-detection/README.md)

## 3. Intuitive Explanation
Detection requires matching predicted boxes to ground truth by IoU and integrating the precision-recall curve (AP). Segmentation uses mIoU and Dice.

## 4. Formal Definition
- **Dice:** $\frac{2|A\cap B|}{|A|+|B|} = \frac{2\text{TP}}{2\text{TP}+\text{FP}+\text{FN}}$.
- **mAP@0.5:0.95:** Average AP over IoU thresholds $0.50, 0.55, \dots, 0.95$.

## 5. Mathematical Derivation
Dice relates to IoU via $\text{Dice} = \frac{2\cdot\text{IoU}}{1 + \text{IoU}}$.

### Detailed Mechanics
1. **mAP@0.5 vs. mAP@0.5:0.95:** `mAP@0.5` checks whether the detector found the object loosely; `mAP@0.5:0.95` averages across 10 IoU thresholds up to `0.95`, penalizing sloppy bounding boxes.
2. **Tracking Metrics:** MOTA penalizes FP, FN, and ID switches; IDF1 and HOTA measure how long a tracker preserves the *same* identity.

## 6. Worked Examples
If $\text{TP}=4, \text{FP}=1, \text{FN}=1$, $\text{IoU} = 4/6 = 0.667$ and $\text{Dice} = 8/10 = 0.80$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Defect detection release gates, per-size AP (small/medium/large), error analysis with confusion matrices.

## 9. Limitations & Failure Modes
Aggregate mAP hides 0% recall on small objects or rare safety-critical classes.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
COCO Detection Evaluation metrics; Padilla et al. (2020), *A Survey on Performance Metrics for Object-Detection Algorithms*.

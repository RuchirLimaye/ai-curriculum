"""Scratch implementations for Quest 07: Precision-Recall Curve and AP@0.5."""
import numpy as np


def compute_iou(box_a: np.ndarray, box_b: np.ndarray) -> float:
    """Compute IoU for two [x1, y1, x2, y2] bounding boxes."""
    x1 = max(float(box_a[0]), float(box_b[0]))
    y1 = max(float(box_a[1]), float(box_b[1]))
    x2 = min(float(box_a[2]), float(box_b[2]))
    y2 = min(float(box_a[3]), float(box_b[3]))

    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = max(0.0, float(box_a[2]) - float(box_a[0])) * max(0.0, float(box_a[3]) - float(box_a[1]))
    area_b = max(0.0, float(box_b[2]) - float(box_b[0])) * max(0.0, float(box_b[3]) - float(box_b[1]))
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def precision_recall_curve(
    pred_boxes: np.ndarray,
    pred_scores: np.ndarray,
    gt_boxes: np.ndarray,
    iou_threshold: float = 0.5,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute single-class precision and recall arrays sorted by confidence descending."""
    n_gt = len(gt_boxes)
    if len(pred_boxes) == 0 or n_gt == 0:
        return np.array([], dtype=float), np.array([], dtype=float)

    order = np.argsort(pred_scores)[::-1]
    matched_gt: set[int] = set()
    tp = np.zeros(len(order), dtype=float)
    fp = np.zeros(len(order), dtype=float)

    for rank, idx in enumerate(order):
        best_iou = 0.0
        best_gt = -1
        for gt_idx, gt_box in enumerate(gt_boxes):
            if gt_idx in matched_gt:
                continue
            iou = compute_iou(pred_boxes[idx], gt_box)
            if iou > best_iou:
                best_iou = iou
                best_gt = gt_idx

        if best_iou >= iou_threshold and best_gt >= 0:
            tp[rank] = 1.0
            matched_gt.add(best_gt)
        else:
            fp[rank] = 1.0

    cum_tp = np.cumsum(tp)
    cum_fp = np.cumsum(fp)
    precisions = cum_tp / (cum_tp + cum_fp)
    recalls = cum_tp / float(n_gt)
    return precisions, recalls


def compute_ap50(
    pred_boxes: np.ndarray,
    pred_scores: np.ndarray,
    gt_boxes: np.ndarray,
    iou_threshold: float = 0.5,
) -> float:
    """Compute Average Precision (all-point monotonic PR interpolation) at IoU >= threshold."""
    precisions, recalls = precision_recall_curve(
        pred_boxes, pred_scores, gt_boxes, iou_threshold=iou_threshold
    )
    if len(precisions) == 0:
        return 0.0

    mrec = np.concatenate(([0.0], recalls, [1.0]))
    mpre = np.concatenate(([0.0], precisions, [0.0]))
    for i in range(len(mpre) - 2, -1, -1):
        mpre[i] = max(mpre[i], mpre[i + 1])

    idx = np.where(mrec[1:] != mrec[:-1])[0]
    ap = float(np.sum((mrec[idx + 1] - mrec[idx]) * mpre[idx + 1]))
    return ap

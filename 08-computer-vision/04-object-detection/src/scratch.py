"""Scratch implementations for Quest 04: IoU, NMS, and Focal Loss."""
import numpy as np


def compute_iou(box_a: np.ndarray, box_b: np.ndarray) -> float:
    """Compute IoU for two [x1, y1, x2, y2] boxes."""
    x1 = max(float(box_a[0]), float(box_b[0]))
    y1 = max(float(box_a[1]), float(box_b[1]))
    x2 = min(float(box_a[2]), float(box_b[2]))
    y2 = min(float(box_a[3]), float(box_b[3]))

    inter_w = max(0.0, x2 - x1)
    inter_h = max(0.0, y2 - y1)
    inter = inter_w * inter_h

    area_a = max(0.0, float(box_a[2]) - float(box_a[0])) * max(0.0, float(box_a[3]) - float(box_a[1]))
    area_b = max(0.0, float(box_b[2]) - float(box_b[0])) * max(0.0, float(box_b[3]) - float(box_b[1]))
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def nms(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float = 0.5) -> list[int]:
    """Greedy Non-Maximum Suppression returning indices of kept boxes."""
    if len(boxes) == 0:
        return []
    order = np.argsort(scores)[::-1].tolist()
    kept: list[int] = []
    while order:
        best = order.pop(0)
        kept.append(best)
        order = [
            idx for idx in order
            if compute_iou(boxes[best], boxes[idx]) <= iou_threshold
        ]
    return kept


def focal_loss(
    probs: np.ndarray,
    targets: np.ndarray,
    alpha: float = 0.25,
    gamma: float = 2.0,
) -> float:
    """Compute mean binary Focal Loss: -alpha_t * (1 - p_t)^gamma * log(p_t)."""
    p = np.clip(np.asarray(probs, dtype=float), 1e-12, 1.0 - 1e-12)
    y = np.asarray(targets, dtype=float)
    p_t = np.where(y == 1.0, p, 1.0 - p)
    alpha_t = np.where(y == 1.0, alpha, 1.0 - alpha)
    loss = -alpha_t * ((1.0 - p_t) ** gamma) * np.log(p_t)
    return float(np.mean(loss))

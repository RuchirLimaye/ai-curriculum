from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

Box = tuple[float, float, float, float]  # (x1, y1, x2, y2)


@dataclass(frozen=True)
class Detection:
    box: Box
    score: float
    label: str


@dataclass(frozen=True)
class SampleRecord:
    sample_id: str
    group_id: str
    label: str


def bgr_to_rgb(hwc_image: Sequence[Sequence[Sequence[int]]]) -> list[list[list[int]]]:
    """Convert an HxWx3 BGR pixel grid to RGB."""
    return [[[px[2], px[1], px[0]] for px in row] for row in hwc_image]


def hwc_to_chw_normalized(
    hwc_image: Sequence[Sequence[Sequence[int]]],
) -> list[list[list[float]]]:
    """Convert HxWxC uint8 [0..255] image to CxHxW float32 [0.0..1.0]."""
    height = len(hwc_image)
    width = len(hwc_image[0]) if height else 0
    channels = len(hwc_image[0][0]) if width else 0
    return [
        [[hwc_image[y][x][c] / 255.0 for x in range(width)] for y in range(height)]
        for c in range(channels)
    ]


def letterbox_box(
    box: Box,
    *,
    src_w: int,
    src_h: int,
    dst_size: int,
) -> Box:
    """Scale and pad (x1, y1, x2, y2) into a square dst_size x dst_size letterbox."""
    scale = min(dst_size / src_w, dst_size / src_h)
    pad_x = (dst_size - src_w * scale) / 2.0
    pad_y = (dst_size - src_h * scale) / 2.0
    x1, y1, x2, y2 = box
    return (
        x1 * scale + pad_x,
        y1 * scale + pad_y,
        x2 * scale + pad_x,
        y2 * scale + pad_y,
    )


def inverse_letterbox_box(
    box: Box,
    *,
    src_w: int,
    src_h: int,
    dst_size: int,
) -> Box:
    """Map predicted letterbox coordinates back to original image pixels."""
    scale = min(dst_size / src_w, dst_size / src_h)
    pad_x = (dst_size - src_w * scale) / 2.0
    pad_y = (dst_size - src_h * scale) / 2.0
    x1, y1, x2, y2 = box
    return (
        max(0.0, min(float(src_w), (x1 - pad_x) / scale)),
        max(0.0, min(float(src_h), (y1 - pad_y) / scale)),
        max(0.0, min(float(src_w), (x2 - pad_x) / scale)),
        max(0.0, min(float(src_h), (y2 - pad_y) / scale)),
    )


def compute_ap50(
    preds: Sequence[Detection],
    ground_truths: Sequence[Box],
    *,
    iou_threshold: float = 0.5,
) -> float:
    """Single-class Average Precision at IoU threshold (e.g. AP@0.5)."""
    if not ground_truths:
        return 1.0 if not preds else 0.0
    ordered = sorted(preds, key=lambda d: -d.score)
    matched: set[int] = set()
    tps: list[int] = []
    for pred in ordered:
        best_iou, best_idx = 0.0, -1
        for idx, gt in enumerate(ground_truths):
            if idx in matched:
                continue
            iou = compute_iou(pred.box, gt)
            if iou > best_iou:
                best_iou, best_idx = iou, idx
        if best_iou >= iou_threshold and best_idx != -1:
            matched.add(best_idx)
            tps.append(1)
        else:
            tps.append(0)
    ap = 0.0
    cum_tp = 0
    for i, tp in enumerate(tps, start=1):
        cum_tp += tp
        if tp == 1:
            ap += cum_tp / i
    return ap / len(ground_truths)


def compute_iou(a: Box, b: Box) -> float:
    ix1 = max(a[0], b[0])
    iy1 = max(a[1], b[1])
    ix2 = min(a[2], b[2])
    iy2 = min(a[3], b[3])
    iw = max(0.0, ix2 - ix1)
    ih = max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter == 0.0:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def non_max_suppression(
    detections: Sequence[Detection],
    *,
    iou_threshold: float = 0.5,
) -> list[Detection]:
    """Per-class greedy NMS."""
    kept: list[Detection] = []
    by_label: dict[str, list[Detection]] = {}
    for det in detections:
        by_label.setdefault(det.label, []).append(det)

    for label_dets in by_label.values():
        ordered = sorted(label_dets, key=lambda d: -d.score)
        while ordered:
            best = ordered.pop(0)
            kept.append(best)
            ordered = [
                d for d in ordered if compute_iou(best.box, d.box) <= iou_threshold
            ]
    return sorted(kept, key=lambda d: -d.score)


def confusion_matrix(
    y_true: Sequence[str],
    y_pred: Sequence[str],
    labels: Sequence[str],
) -> dict[str, dict[str, int]]:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have equal length")
    matrix = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        matrix[t][p] += 1
    return matrix


def macro_f1(y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str]) -> float:
    cm = confusion_matrix(y_true, y_pred, labels)
    f1s: list[float] = []
    for lbl in labels:
        tp = cm[lbl][lbl]
        fp = sum(cm[other][lbl] for other in labels if other != lbl)
        fn = sum(cm[lbl][other] for other in labels if other != lbl)
        denom = 2 * tp + fp + fn
        f1s.append((2 * tp / denom) if denom > 0 else 0.0)
    return sum(f1s) / len(labels) if labels else 0.0


def class_imbalance_report(records: Sequence[SampleRecord]) -> dict[str, float]:
    if not records:
        return {}
    counts: dict[str, int] = {}
    for r in records:
        counts[r.label] = counts.get(r.label, 0) + 1
    total = len(records)
    return {lbl: cnt / total for lbl, cnt in sorted(counts.items())}


def find_group_leakage(
    train: Sequence[SampleRecord],
    val: Sequence[SampleRecord],
) -> set[str]:
    """Return group_ids appearing in both train and val splits."""
    return {r.group_id for r in train} & {r.group_id for r in val}

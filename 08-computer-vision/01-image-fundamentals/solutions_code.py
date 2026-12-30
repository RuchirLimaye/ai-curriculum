"""Runnable reference solutions for 05-vision / 01-cv-fundamentals worksheet."""
from __future__ import annotations

from dataclasses import dataclass

Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class Det:
    box: Box
    score: float
    label: str


def compute_iou(a: Box, b: Box) -> float:
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter == 0.0:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def nms(dets: list[Det], iou_threshold: float = 0.5) -> list[Det]:
    kept: list[Det] = []
    ordered = sorted(dets, key=lambda d: -d.score)
    while ordered:
        best = ordered.pop(0)
        kept.append(best)
        ordered = [
            d for d in ordered if d.label != best.label or compute_iou(best.box, d.box) <= iou_threshold
        ]
    return kept


def macro_f1(y_true: list[str], y_pred: list[str], labels: tuple[str, ...]) -> float:
    scores = []
    for lbl in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p == lbl)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lbl and p == lbl)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lbl and p != lbl)
        denom = 2 * tp + fp + fn
        scores.append((2 * tp / denom) if denom > 0 else 0.0)
    return sum(scores) / len(labels)


def find_group_leakage(train_groups: list[str], val_groups: list[str]) -> set[str]:
    return set(train_groups) & set(val_groups)


if __name__ == "__main__":
    assert abs(compute_iou((0, 0, 10, 10), (5, 5, 15, 15)) - (25 / 175)) < 1e-9
    kept = nms([Det((0, 0, 10, 10), 0.9, "person"), Det((1, 1, 10, 10), 0.7, "person")], 0.5)
    assert len(kept) == 1 and kept[0].score == 0.9
    assert macro_f1(["ok"] * 9 + ["defect"], ["ok"] * 10, ("ok", "defect")) < 0.5
    assert find_group_leakage(["cam1", "cam2"], ["cam2", "cam3"]) == {"cam2"}
    print("01-cv-fundamentals solutions_code.py: all assertions passed.")

from .fundamentals import box_iou
def nms(boxes: list[tuple[float, float, float, float]], scores: list[float], iou_thresh: float = 0.5) -> list[int]:
    order = sorted(range(len(boxes)), key=lambda i: scores[i], reverse=True)
    keep = []
    while order:
        i = order.pop(0)
        keep.append(i)
        order = [j for j in order if box_iou(boxes[i], boxes[j]) <= iou_thresh]
    return keep

from __future__ import annotations

import json
import sys

from .vision import (
    Detection,
    SampleRecord,
    class_imbalance_report,
    find_group_leakage,
    letterbox_box,
    macro_f1,
    non_max_suppression,
)


def run_demo() -> None:
    scaled = letterbox_box((20, 10, 120, 90), src_w=200, src_h=100, dst_size=100)
    kept = non_max_suppression(
        [
            Detection((0, 0, 10, 10), 0.95, "helmet"),
            Detection((1, 1, 10, 10), 0.80, "helmet"),
            Detection((20, 20, 30, 30), 0.72, "vest"),
        ],
        iou_threshold=0.5,
    )
    train = [SampleRecord("s1", "site_1", "ok"), SampleRecord("s2", "site_2", "defect")]
    val = [SampleRecord("s3", "site_1", "ok")]
    print(
        json.dumps(
            {
                "letterbox_box": scaled,
                "nms_kept_count": len(kept),
                "macro_f1_dummy_imbalanced": round(
                    macro_f1(["ok"] * 9 + ["defect"], ["ok"] * 10, ("ok", "defect")), 4
                ),
                "class_ratios": class_imbalance_report(train),
                "leaky_groups_detected": sorted(find_group_leakage(train, val)),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m cv_lab [demo]", file=sys.stderr)
        sys.exit(2)

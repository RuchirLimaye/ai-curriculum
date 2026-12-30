from __future__ import annotations

import json
import sys

from . import (
    ColPaliPageIndex,
    PageImage,
    character_error_rate,
    field_f1,
    route_page,
    validate_invoice,
)


def run_demo() -> None:
    idx = ColPaliPageIndex()
    idx.add_page(PageImage("q4_report.pdf", 1, ((0.1, 0.9), (0.2, 0.1))))
    idx.add_page(PageImage("q4_report.pdf", 2, ((0.95, 0.05), (0.8, 0.2))))
    hits = idx.search(((1.0, 0.0),), top_k=2)

    valid_ok, valid_msg = validate_invoice({"subtotal": 100.0, "tax": 10.0, "total": 110.0})
    bad_ok, bad_msg = validate_invoice({"subtotal": 100.0, "tax": 10.0, "total": 180.0})

    print(
        json.dumps(
            {
                "cer_sample": round(character_error_rate("INV-1O42", "INV-1042"), 4),
                "field_f1_sample": field_f1({"id": "1", "total": "110"}, {"id": "1", "total": "110"}),
                "route_clean_text": route_page(text_sample="Standard refund policy applies to all orders.", has_charts_or_handwriting=False),
                "route_garbled_scan": route_page(text_sample="x#9@!??123456789012345", has_charts_or_handwriting=False),
                "invoice_valid": (valid_ok, valid_msg),
                "invoice_mismatch": (bad_ok, bad_msg),
                "colpali_top_pages": hits,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m docai_lab [demo]", file=sys.stderr)
        sys.exit(2)

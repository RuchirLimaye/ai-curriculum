from __future__ import annotations

import json
import sys

from . import ServingGateway, estimate_vram_gb


def run_demo() -> None:
    gw = ServingGateway(max_pending=4)
    small_res = gw.handle_request("Summarize ticket #12", complexity=0.2)
    large_res = gw.handle_request("Refactor distributed lock across 5 services", complexity=0.9)
    print(
        json.dumps(
            {
                "vram_7b_fp16_gb": round(estimate_vram_gb(7.0, 2.0, active_seqs=8), 2),
                "vram_7b_int4_gb": round(estimate_vram_gb(7.0, 0.5, active_seqs=8), 2),
                "small_route": small_res.__dict__,
                "large_route": large_res.__dict__,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m serving_lab [demo]", file=sys.stderr)
        sys.exit(2)

from __future__ import annotations

import json
import sys

from .registry import (
    BundleRegistry,
    CanaryStats,
    ReleaseBundle,
    evaluate_canary,
    population_stability_index,
)


def run_demo() -> None:
    reg = BundleRegistry()
    reg.register(ReleaseBundle("v1", "llama-8b", "p1", "bge-small", "idx-1"))
    reg.register(ReleaseBundle("v2", "llama-8b", "p2", "bge-base", "idx-2"))
    reg.promote("v1")
    reg.promote("v2")

    ok, reason = evaluate_canary(
        CanaryStats(0.01, 200.0, 0.04),
        CanaryStats(0.01, 210.0, 0.15),  # empty retrieval spiked -> rollback
    )
    if not ok:
        reg.rollback()

    print(
        json.dumps(
            {
                "canary_decision": (ok, reason),
                "active_bundle_after_check": reg.active.version,
                "psi_drift": population_stability_index([0.6, 0.3, 0.1], [0.2, 0.3, 0.5]),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m mlops_lab [demo]", file=sys.stderr)
        sys.exit(2)

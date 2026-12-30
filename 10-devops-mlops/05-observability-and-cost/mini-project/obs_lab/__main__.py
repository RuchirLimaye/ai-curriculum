from __future__ import annotations

import json
import sys

from .telemetry import RequestSpan, TelemetryCollector, TenantBudgetGuard


def run_demo() -> None:
    col = TelemetryCollector()
    for i in range(19):
        col.record(RequestSpan(f"t-{i}", "acme", 200, 120.0 + i * 5, 0.002))
    col.record(RequestSpan("t-19", "acme", 502, 2400.0, 0.001, empty_retrieval=True))

    guard = TenantBudgetGuard(daily_limit_usd=0.05)
    print(
        json.dumps(
            {
                "red_summary": col.red_summary(),
                "burn_alert_triggered": col.slo_burn_alert(slo_availability=0.995, burn_multiplier=5.0),
                "budget_allow_0.03": guard.allow_and_charge("acme", 0.03),
                "budget_allow_extra_0.03": guard.allow_and_charge("acme", 0.03),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m obs_lab [demo]", file=sys.stderr)
        sys.exit(2)

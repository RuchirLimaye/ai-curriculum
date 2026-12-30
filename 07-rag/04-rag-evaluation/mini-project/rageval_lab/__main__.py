from __future__ import annotations

import json
import sys

from . import EvalRecord, ci_regression_gate, evaluate_suite


def run_demo() -> None:
    baseline_records = [
        EvalRecord("q1", True, frozenset({"c1"}), ("c1", "c2"), ("c1",), False),
        EvalRecord("q2", True, frozenset({"c3"}), ("c2", "c3"), ("c3",), False),
        EvalRecord("q3", False, frozenset(), (), (), True),
    ]
    candidate_records = [
        EvalRecord("q1", True, frozenset({"c1"}), ("c1", "c2"), ("c1",), False),
        EvalRecord("q2", True, frozenset({"c3"}), ("c3", "c2"), ("c3",), False),  # improved MRR
        EvalRecord("q3", False, frozenset(), (), (), True),
    ]
    base_rep = evaluate_suite(baseline_records, k=2)
    cand_rep = evaluate_suite(candidate_records, k=2)
    passed, failures = ci_regression_gate(base_rep, cand_rep)
    print(
        json.dumps(
            {
                "baseline": base_rep.__dict__,
                "candidate": cand_rep.__dict__,
                "ci_gate_passed": passed,
                "failures": failures,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m rageval_lab [demo]", file=sys.stderr)
        sys.exit(2)

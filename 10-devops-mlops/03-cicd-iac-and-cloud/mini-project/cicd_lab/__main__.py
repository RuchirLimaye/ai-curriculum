from __future__ import annotations

import json
import sys
from pathlib import Path

from .validator import check_iac_policy, validate_workflow_text


def run_demo() -> None:
    wf_path = Path(__file__).resolve().parent.parent / "ci.example.yml"
    wf_errors = validate_workflow_text(wf_path.read_text(encoding="utf-8"))
    iac_errors = check_iac_policy(
        [
            {"type": "bucket", "name": "rag-docs", "encrypted": True, "public_access": False},
            {"type": "security_group", "name": "db-sg", "ingress": [{"cidr": "10.0.0.0/16", "port": 5432}]},
        ]
    )
    print(json.dumps({"workflow_errors": wf_errors, "iac_violations": iac_errors}, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m cicd_lab [demo]", file=sys.stderr)
        sys.exit(2)

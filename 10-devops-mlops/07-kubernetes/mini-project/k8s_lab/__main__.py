from __future__ import annotations

import json
import sys
from pathlib import Path

from .linter import lint_manifest_text


def run_demo() -> None:
    manifest = Path(__file__).resolve().parent.parent / "deployment.example.yaml"
    errors = lint_manifest_text(manifest.read_text(encoding="utf-8"))
    print(json.dumps({"manifest": manifest.name, "lint_errors": errors}, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m k8s_lab [demo]", file=sys.stderr)
        sys.exit(2)

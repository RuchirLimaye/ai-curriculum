from __future__ import annotations

import json
import sys

from .store import VectorCatalog, VectorPoint


def run_demo() -> None:
    cat = VectorCatalog()
    v1 = cat.create_collection("docs_v1", dims=4)
    v1.upsert(
        [
            VectorPoint("p1", (0.9, 0.1, 0.0, 0.2), "acme"),
            VectorPoint("p2", (0.85, 0.15, 0.05, 0.1), "acme"),
            VectorPoint("p3", (-0.9, 0.1, 0.4, -0.2), "acme"),
            VectorPoint("p4", (0.99, 0.0, 0.0, 0.0), "other_tenant"),
        ]
    )
    cat.set_alias("docs_live", "docs_v1")
    live = cat.resolve("docs_live")
    exact = live.search_exact((0.92, 0.12, 0.0, 0.15), tenant_id="acme", top_k=2)
    quant = live.search_binary_rescored((0.92, 0.12, 0.0, 0.15), tenant_id="acme", top_k=2, oversample=3)
    print(json.dumps({"collection": live.name, "exact": exact, "binary_rescored": quant}, indent=2))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m vectordb_lab [demo]", file=sys.stderr)
        sys.exit(2)

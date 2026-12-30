from __future__ import annotations

import json
import sys

from . import multi_query_rrf, route_query, run_ablation


def run_demo() -> None:
    corpus = {
        "refund policy": ["doc_refund"],
        "return window days": ["doc_refund"],
        "error e-402": ["doc_err"],
        "gateway timeout": ["doc_err"],
    }

    def base_ret(q: str) -> list[str]:
        return corpus.get(q.lower(), [])

    def adv_ret(q: str) -> list[str]:
        rewrites = [q, "return window days" if "send back" in q.lower() else q]
        return multi_query_rrf(rewrites, base_ret, top_k=2)

    ablation = run_ablation(
        [("refund policy", "doc_refund"), ("how to send back item", "doc_refund")],
        base_ret,
        adv_ret,
    )
    print(
        json.dumps(
            {
                "route_sql": route_query("How many orders failed?"),
                "route_vector": route_query("What is the refund policy?"),
                "ablation_multi_query": ablation,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m advrag_lab [demo]", file=sys.stderr)
        sys.exit(2)

from __future__ import annotations

import json
import sys

from .pipeline import Chunk, EvalItem, RAGIndex, answer_question, evaluate_rag


def run_demo() -> None:
    index = RAGIndex()
    added = index.upsert_chunks(
        [
            Chunk("refund#0", "refund", "tenant_a", "Refunds are allowed within 14 days of purchase."),
            Chunk("err#0", "errors", "tenant_a", "Error E-402 means payment gateway timeout."),
            Chunk("sla#0", "sla", "tenant_a", "Enterprise SLA guarantees 99.9% uptime."),
            Chunk("secret#0", "secret", "tenant_b", "Tenant B confidential acquisition plan."),
        ]
    )
    ans = answer_question(index, "What does error E-402 mean?", tenant_id="tenant_a", top_k=2)
    blocked = answer_question(index, "confidential acquisition plan", tenant_id="tenant_a", top_k=2)
    metrics = evaluate_rag(
        index,
        [
            EvalItem("refund window days", "tenant_a", "refund#0"),
            EvalItem("error E-402", "tenant_a", "err#0"),
        ],
        top_k=2,
    )
    print(
        json.dumps(
            {
                "chunks_indexed": added,
                "answer": ans.answer,
                "citations": ans.citations,
                "valid_citations": ans.valid_citations,
                "cross_tenant_retrieved": blocked.retrieved_ids,
                "eval_recall_at_2": metrics.recall_at_k,
                "eval_citation_valid_rate": metrics.citation_valid_rate,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m rag_baseline [demo]", file=sys.stderr)
        sys.exit(2)

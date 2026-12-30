from __future__ import annotations

import json
import sys

from . import (
    EvalCase,
    LLMClient,
    LLMRequest,
    Message,
    MockTransport,
    SchemaField,
    build_delimited_user_message,
    extract_structured,
    run_eval,
)


def run_demo() -> None:
    responses = iter(
        [
            '```json\n{"category": "billing", "confidence": 1.5}\n```',  # triggers repair
            '{"category": "billing", "confidence": 0.93}',
        ]
    )
    client = LLMClient(
        primary=MockTransport(lambda _req: next(responses)),
        sleep_fn=lambda _s: None,
    )
    schema = (
        SchemaField("category", str, choices=("billing", "auth", "bug")),
        SchemaField("confidence", float, min_value=0.0, max_value=1.0),
    )
    user_msg = build_delimited_user_message(
        "Invoice #99 charged twice; contact alice@example.com with key sk-secret12345"
    )
    req = LLMRequest(
        messages=(
            Message("system", "Classify support ticket into JSON {category, confidence}."),
            user_msg,
        ),
        model="mock-small",
        prompt_version="v1.0",
    )
    extracted, resp = extract_structured(client, req, schema, max_repairs=1)
    report = run_eval(
        [EvalCase("c1", "charged twice", "billing"), EvalCase("c2", "2FA broken", "auth")],
        lambda txt: "billing" if "charged" in txt else "auth",
    )
    print(
        json.dumps(
            {
                "extracted": extracted,
                "model": resp.model,
                "cost_usd": round(resp.cost_usd, 6),
                "eval_pass_rate": report.pass_rate,
                "redacted_logs": client.log_sink,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m llm_client [demo]", file=sys.stderr)
        sys.exit(2)

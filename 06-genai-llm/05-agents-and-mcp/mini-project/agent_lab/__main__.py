from __future__ import annotations

import json
import sys

from . import AgentRuntime, MCPRegistry, ToolCallProposal, ToolDefinition


def build_default_registry() -> MCPRegistry:
    reg = MCPRegistry()
    reg.register(
        ToolDefinition(
            name="get_order",
            allowed_roles=("viewer", "support"),
            requires_approval=False,
            arg_types={"order_id": str},
            handler=lambda args: f"Order {args['order_id']}: status=delivered, total=$42",
        )
    )
    reg.register(
        ToolDefinition(
            name="issue_refund",
            allowed_roles=("support",),
            requires_approval=True,
            arg_types={"order_id": str, "amount_usd": int},
            handler=lambda args: f"Refunded ${args['amount_usd']} for {args['order_id']}",
        )
    )
    return reg


def run_demo() -> None:
    runtime = AgentRuntime(registry=build_default_registry(), max_steps=4)

    def planner(step: int, obs: list[str]) -> ToolCallProposal | str:
        if step == 1:
            return ToolCallProposal("get_order", {"order_id": "ORD-101"})
        return f"Verified order info: {obs[-1]}"

    res = runtime.run(planner, user_role="viewer")
    print(
        json.dumps(
            {
                "status": res.status,
                "final_answer": res.final_answer,
                "steps_taken": res.steps_taken,
                "audit_log": res.audit_log,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m agent_lab [demo]", file=sys.stderr)
        sys.exit(2)

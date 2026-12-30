"""Runnable reference solutions for 03-genai-llm / 04-agents-and-mcp worksheet."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToolSpec:
    name: str
    allowed_roles: tuple[str, ...]
    requires_approval: bool
    required_args: dict[str, type]


def validate_tool_call(
    tool_name: str,
    args: dict,
    allowlist: dict[str, ToolSpec],
    user_role: str,
    *,
    approval_granted: bool = False,
) -> str:
    if tool_name not in allowlist:
        return f"blocked: unknown tool '{tool_name}'"
    spec = allowlist[tool_name]
    if user_role not in spec.allowed_roles:
        return f"blocked: role '{user_role}' not authorized for '{tool_name}'"
    if spec.requires_approval and not approval_granted:
        return f"blocked: '{tool_name}' requires human approval"
    for arg_name, expected_type in spec.required_args.items():
        if arg_name not in args or not isinstance(args[arg_name], expected_type):
            return f"blocked: invalid or missing arg '{arg_name}'"
    return "ok"


def run_bounded_loop(planned_steps: list[str], *, max_steps: int = 5) -> str:
    for idx, _step in enumerate(planned_steps, start=1):
        if idx > max_steps:
            return "max_steps_exceeded"
    return "completed"


if __name__ == "__main__":
    allowlist = {
        "get_order": ToolSpec("get_order", ("viewer", "support"), False, {"order_id": str}),
        "issue_refund": ToolSpec("issue_refund", ("support",), True, {"order_id": str, "amount": int}),
    }
    assert validate_tool_call("get_order", {"order_id": "ORD-1"}, allowlist, "viewer") == "ok"
    assert validate_tool_call("rm_rf", {}, allowlist, "support").startswith("blocked:")
    assert validate_tool_call("issue_refund", {"order_id": "1", "amount": 10}, allowlist, "viewer").startswith("blocked:")
    assert validate_tool_call("issue_refund", {"order_id": "1", "amount": 10}, allowlist, "support", approval_granted=False).startswith("blocked:")
    assert validate_tool_call("issue_refund", {"order_id": "1", "amount": 10}, allowlist, "support", approval_granted=True) == "ok"
    assert run_bounded_loop(["a"] * 7, max_steps=5) == "max_steps_exceeded"
    print("04-agents-and-mcp solutions_code.py: all assertions passed.")

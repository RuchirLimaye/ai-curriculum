from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    allowed_roles: tuple[str, ...]
    requires_approval: bool
    arg_types: dict[str, type]
    handler: Callable[[dict[str, Any]], str]
    timeout_s: float = 2.0


@dataclass(frozen=True)
class ToolCallProposal:
    tool_name: str
    args: dict[str, Any]


@dataclass(frozen=True)
class AgentResult:
    status: str  # "completed" | "blocked" | "max_steps_exceeded"
    final_answer: str
    steps_taken: int
    audit_log: tuple[dict[str, Any], ...]


class MCPRegistry:
    """Allowlisted tool & resource registry with schema, role, and approval checks."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        self._tools[tool.name] = tool

    def execute(
        self,
        proposal: ToolCallProposal,
        *,
        user_role: str,
        approval_granted: bool,
    ) -> tuple[bool, str]:
        tool = self._tools.get(proposal.tool_name)
        if tool is None:
            return False, f"denied: tool '{proposal.tool_name}' not in allowlist"
        if user_role not in tool.allowed_roles:
            return False, f"denied: role '{user_role}' cannot call '{tool.name}'"
        if tool.requires_approval and not approval_granted:
            return False, f"denied: tool '{tool.name}' requires human approval"

        # Reject unexpected keys and enforce exact parameter types
        unknown_keys = set(proposal.args.keys()) - set(tool.arg_types.keys())
        if unknown_keys:
            return False, f"denied: unexpected args {sorted(unknown_keys)}"
        for key, expected in tool.arg_types.items():
            val = proposal.args.get(key)
            if expected is int and isinstance(val, bool):
                return False, f"denied: arg '{key}' must be int, not bool"
            if val is None or not isinstance(val, expected):
                return False, f"denied: arg '{key}' must be {expected.__name__}"

        start = time.perf_counter()
        output = tool.handler(proposal.args)
        elapsed = time.perf_counter() - start
        if elapsed > tool.timeout_s:
            return False, f"denied: tool '{tool.name}' exceeded timeout {tool.timeout_s}s"
        return True, output


@dataclass
class AgentRuntime:
    registry: MCPRegistry
    max_steps: int = 5
    audit_log: list[dict[str, Any]] = field(default_factory=list)

    def run(
        self,
        planner: Callable[[int, list[str]], ToolCallProposal | str],
        *,
        user_role: str,
        approval_granted: bool = False,
    ) -> AgentResult:
        observations: list[str] = []
        for step in range(1, self.max_steps + 1):
            decision = planner(step, observations)
            if isinstance(decision, str):
                return AgentResult(
                    status="completed",
                    final_answer=decision,
                    steps_taken=step,
                    audit_log=tuple(self.audit_log),
                )

            ok, outcome = self.registry.execute(
                decision,
                user_role=user_role,
                approval_granted=approval_granted,
            )
            self.audit_log.append(
                {
                    "step": step,
                    "user_role": user_role,
                    "tool": decision.tool_name,
                    "arg_keys": sorted(decision.args.keys()),
                    "allowed": ok,
                    "outcome_preview": outcome[:80],
                }
            )
            if not ok:
                return AgentResult(
                    status="blocked",
                    final_answer=outcome,
                    steps_taken=step,
                    audit_log=tuple(self.audit_log),
                )
            observations.append(outcome)

        return AgentResult(
            status="max_steps_exceeded",
            final_answer="Stopped: max_steps budget reached",
            steps_taken=self.max_steps,
            audit_log=tuple(self.audit_log),
        )

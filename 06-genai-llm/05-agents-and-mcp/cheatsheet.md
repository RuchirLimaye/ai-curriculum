# 04 - Agents & MCP: Cheatsheet

## Workflows vs. agents
- Prefer a **deterministic workflow** when steps are known; use an **agent loop** only when next steps depend on observations.

## Mandatory runtime guardrails
1. **Allowlist:** Only registered tools can be called; reject unknown names.
2. **Per-tool auth:** Check `user.role` against tool's allowed roles (never let the LLM decide permissions).
3. **Schema validation:** Validate types, ranges, and enums before execution.
4. **Human approval:** Require explicit approval token for mutating/consequential actions.
5. **Bounds:** Enforce `max_steps`, `max_cost_usd`, and per-tool `timeout_s`.
6. **Audit log:** Record every tool call (redacted args, caller, outcome).

## MCP primitives
- **Tools:** Model-invoked actions with JSON Schema.
- **Resources:** Read-only URI data.
- **Prompts:** Reusable server-provided templates.

## Never expose
- Arbitrary shell (`bash`/`exec`), arbitrary SQL (`SELECT/DROP ...`), or unrestricted HTTP fetch (`SSRF`).

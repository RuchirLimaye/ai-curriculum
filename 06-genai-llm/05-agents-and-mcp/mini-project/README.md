# Bounded Allowlisted Agent & MCP Server Mini-Project

**Module:** 03-genai-llm / 04 Agents & MCP | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `mcp`, `langgraph` in `requirements.txt`)

## Goal
Implement a safe, bounded, allowlisted tool-calling agent & MCP-style registry with explicit parameter schemas, per-tool role authorization, human-in-the-loop approval for consequential actions, per-tool timeouts, `max_steps` bounds, redacted audit logs, and adversarial tests.

## Files
| File | Purpose |
|---|---|
| `agent_lab/runtime.py` | `MCPRegistry`, `ToolDefinition`, `AgentRuntime` (allowlist, role auth, schema validation, approval gate, `max_steps`, timeout, audit log) |
| `agent_lab/__main__.py` | Runnable CLI demo (`python3 -m agent_lab demo`) |
| `tests/test_agent.py` | 7 unit & adversarial tests (normal tool flow, unknown tool blocked, role denied, unapproved write blocked, indirect injection blocked, max_steps, timeout) |

## Run
```bash
cd 03-genai-llm/04-agents-and-mcp/mini-project
python3 -m agent_lab demo
python3 -m unittest discover -s tests -v
```

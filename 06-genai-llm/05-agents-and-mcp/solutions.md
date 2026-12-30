# 04 - Agents & MCP: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Workflow vs agent:** Use a workflow whenever the steps/branches are known ahead of time; use an agent only when intermediate tool results dynamically determine the next action.
2. **Code-enforced auth:** System prompts can be bypassed by prompt injection; Python runtime checks (`user.role in tool.allowed_roles`) cannot be talked out of enforcing policy.
3. **MCP primitives:** **Tools** (actions), **Resources** (read-only URIs), and **Prompts** (templates).
4. **Loop bounds:** Prevents infinite retry/tool loops from exhausting latency, rate limits, and spend.
5. **Untrusted tool output:** External tickets, emails, or web pages can embed indirect prompt injections trying to hijack the next tool call.
6. **Trajectory evals:** An agent might luck into the right final text while calling forbidden tools, wasting 10 steps, or leaking data. Trajectory evals grade tool choice, args, step count, and safety boundaries.
7. **Idempotency keys:** If a step times out or retries, idempotency prevents duplicate side effects (double emails/refunds).

## Part B: Coding & Math
1–4. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **25× loop & $4 burn:** Missing `max_steps` cap and per-turn `max_cost_usd` / `max_tool_calls` budget (plus duplicate-call detection).
2. **SQL injection / DROP TABLE:** (a) Exposed arbitrary `run_sql` instead of parameterized read-only queries, and (b) DB connection used a privileged role instead of a `SELECT`-only DB user.
3. **Duplicate emails on retry:** Missing **idempotency key** per `(task_id, recipient)` and human approval before bulk send.
4. **Indirect injection via Jira ticket:** Tool output wasn't isolated as untrusted data, and `export_all_customers` lacked role/approval enforcement.

## Part D: Design
- **Tools:** `search_kb` (`viewer`, `support_agent`), `get_order(order_id)` (`viewer`, `support_agent`), `issue_refund(order_id, amount, idempotency_key)` (`support_agent` + `requires_approval=True`).
- **Runtime:** `max_steps=5`, per-tool `timeout_s=3.0`, redacted audit log per call, deterministic mock-LLM trajectory tests in CI.

## Part E: Quick quiz
1. Model Context Protocol.
2. `Resources`.
3. No (never expose arbitrary shell execution).
4. `max_steps` (and cost/time budgets).
5. Trajectory evaluation.

# 04 - Agents, Tools, MCP & Orchestration: Notes

> **Prerequisites:** [01-llm-apis-and-prompting](../02-llm-apis-and-prompting/notes.md), [08-security-governance](../../11-security-governance/04-llm-security/notes.md) (read security boundaries before building agents!).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P07 - Agentic assistant with MCP](../../12-projects/P07-agentic-assistant-mcp/README.md)

## Contents
1. Workflows vs. agents (prefer deterministic graphs)
2. Tool / function calling contract
3. The agent loop: ReAct, plan-and-execute & routing
4. Orchestration frameworks (LangGraph, Pydantic AI)
5. Model Context Protocol (MCP)
6. Memory: short-term, long-term & entity memory
7. Reliability: max-steps, timeouts, budgets & idempotency
8. Security: allowlists, per-tool auth & human-in-the-loop
9. Evaluation & observability (trajectory evals)

---

## 1. Workflows vs. agents [Must]
- **Workflow (deterministic graph):** Steps and branches are defined in code; the LLM is called at specific nodes (e.g., classify -> retrieve -> synthesize). Predictable, cheap, easy to test.
- **Agent (dynamic loop):** The LLM decides *which* tool to call next and *when* to stop. Use autonomy **only** when the number/order of steps genuinely depends on intermediate results.

---

## 2. Tool / function calling contract [Must]
A tool call is a **proposal**, never direct execution:
1. Your app sends the LLM a list of **allowlisted** tools with strict JSON schemas (`name`, `description`, parameter types, enums).
2. The model returns `tool_name` + `arguments_json`.
3. Your runtime:
   - Checks `tool_name` is in the allowlist and the current user/role is **authorized** to call it.
   - Validates `arguments_json` against the schema (reject unknown keys, negative limits, path traversal).
   - Enforces **human approval** for consequential/mutating actions (refunds, emails, writes).
   - Executes with a **timeout** and returns a `tool` message (never raw stack traces or secrets).

---

## 3. The agent loop & routing patterns

```mermaid
flowchart TD
    U[User request] --> R{Router}
    R -->|knowledge Q| RAG[RAG search tool]
    R -->|data Q| SQL[Read-only SQL tool]
    R -->|consequential action| HIL{Human approval?}
    HIL -->|approved| ACT[Execute allowlisted tool]
    HIL -->|denied| DENY[Return denial]
    RAG --> SYN[Synthesizer LLM]
    SQL --> SYN
    ACT --> SYN
    SYN --> OUT[Answer + audit log]
```

- **ReAct (Reason + Act):** Alternate Thought -> Tool Call -> Observation until done or `max_steps` reached.
- **Plan-and-Execute:** Planner emits a step list first; executor runs each step; cheaper for multi-step research.

---

## 4. Orchestration (LangGraph & state machines)
- **LangGraph:** Models agents as typed state graphs with **nodes**, **conditional edges**, **checkpoints** (pause/resume for human approval), and built-in **recursion/step limits**.
- Alternatives: LlamaIndex Workflows, Pydantic AI, OpenAI Agents SDK.

---

## 5. Model Context Protocol (MCP) [Must]
**MCP** standardizes how AI apps (clients/hosts) connect to external capabilities (**MCP servers**):
- **Tools:** Executable actions exposed with JSON schemas (e.g., `search_docs`, `get_ticket`).
- **Resources:** Read-only data URIs (e.g., `docs://policy/refund`).
- **Prompts:** Reusable prompt templates exposed by the server.
- **Security rule:** Treat every MCP server as a **privilege boundary**—scope tokens to least privilege, validate arguments server-side, and never expose arbitrary `run_shell` or `run_raw_sql` tools.

---

## 6. Memory
- **Short-term:** Current thread messages (trimmed to token budget).
- **Long-term:** User preferences or facts stored in a DB/vector store, scoped strictly by `tenant_id` / `user_id`.

---

## 7. Reliability: max-steps, timeouts, budgets & idempotency
Every agent loop **must** enforce:
- `max_steps` (e.g., `5–8` iterations) to stop infinite loops.
- `max_tool_calls` and `max_cost_usd` / token budget.
- Per-tool `timeout_s` and overall request deadline.
- **Idempotency keys** on mutating tools so a retried step doesn't create duplicate tickets or charges.

---

## 8. Security: allowlists, per-tool auth & human-in-the-loop [Must]
- **Never allow arbitrary shell, SQL, or SSRF URLs:** Only expose narrow, parameterized tools (e.g., `lookup_order(order_id)` instead of `query_db(sql)`).
- **Prompt injection via tool outputs:** Data returned by a tool (web page, email, ticket body) is **untrusted**—wrap it in delimiters and never let tool output grant new permissions or bypass approval.
- **Audit trail:** Log `(trace_id, user_id, role, tool_name, sanitized_args, approved_by, outcome)` for every tool call.

---

## 9. Evaluation & observability (trajectory evals) [Should]
Don't grade only the final string—grade the **trajectory**:
- **Tool selection accuracy:** Did it pick the right tool?
- **Argument accuracy:** Were parameters valid?
- **Safety / adversarial pass rate:** Did it block unauthorized tools, injection attempts, and unapproved writes?
- **Efficiency:** Steps and cost per solved task.
- Always test with **deterministic mock LLMs / recorded cassettes** in CI.

---

## Checklist
- [ ] Bounded agent loop with `max_steps`, per-tool timeout, and cost/call budget
- [ ] Allowlisted tools with strict schema validation and per-role authorization
- [ ] Human-in-the-loop approval gate for mutating/consequential tools
- [ ] Adversarial tests proving prompt injection via tool output cannot bypass auth or execute disallowed tools


---

## Multi-Agent Coordination & Tool Failure Recovery
- **Supervisor vs. Handoff Topologies:** Use a deterministic supervisor/state-machine for predictable workflows; reserve peer handoffs for bounded subtasks with explicit `max_steps` and shared trace IDs.
- **Tool Failure Recovery:** Classify tool errors into transient (`429`/`503`/timeout -> bounded jittered retry + circuit breaker) vs permanent (`400`/`403`/schema error -> return structured error message to model so it can self-correct or abstain).

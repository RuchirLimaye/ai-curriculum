# P07 - Agentic Assistant with MCP

**Level:** Advanced | **Depends on:** P03, P06 | **Feeds:** P09, P10

## Goal
A tool-using assistant that answers knowledge questions (RAG), analyses data (SQL), and performs actions safely.

## Architecture
```mermaid
flowchart TD
    U[User] --> API[FastAPI + SSE]
    API --> G[LangGraph state machine]
    G --> RT{Router}
    RT --> T1[MCP server 1: RAG search - from P03]
    RT --> T2[MCP server 2: read-only SQL]
    RT --> T3[MCP server 3: ticket/email create - needs approval]
    RT --> T4[Sandboxed code interpreter]
    T3 --> HIL[Human approval]
    T1 --> SYN[Synthesiser]
    T2 --> SYN
    T4 --> SYN
    HIL --> SYN
    SYN --> GR[Guardrails]
    GR --> OUT[Answer]
    G --> CK[(Checkpoint store Postgres)]
    G --> TR[Langfuse traces]
```

## Requirements
- Build 2+ custom **MCP servers** (e.g. P03 retriever, SQL) and consume them from the agent
- LangGraph with persistent checkpoints, max-steps, token/cost budget, timeout
- Text-to-SQL with schema retrieval, read-only DB role, query validation
- Human-in-the-loop approval for write actions
- Prompt-injection tests (malicious docs/tool outputs) and mitigations
- Trajectory eval: task success, tool accuracy, steps, cost; 30+ scenarios

## Deliverables / Done when
- [ ] Agent passes >80% of scenarios
- [ ] Red-team report with fixes
- [ ] Trace screenshots with cost per task

## Skills practised
Agents, MCP, orchestration, safety, evaluation, observability.

---

## Three-Stage Maturity Roadmap

### LEVEL 1 — Functional Prototype
- Core end-to-end functionality running locally with deterministic inputs/mocks.
- Reproducible execution (`make run` or `python3 -m ...`) and pinned dependencies.
- Unit tests covering normal, boundary, and invalid-input cases.

### LEVEL 2 — Production Engineering
- Containerized deployment (`Dockerfile`, `docker-compose.yml`, non-root user, healthchecks).
- Security: input validation, auth/tenant isolation, no hardcoded secrets, PII redaction.
- Structured logging, Prometheus/OTel metrics, graceful error handling, and integration tests.

### LEVEL 3 — Engineering Optimization
- Performance benchmarks (`p50`/`p95`/`p99` latency, throughput, memory/VRAM footprint).
- Bottleneck analysis & ablation studies comparing baseline vs. optimized configuration.
- Cost-per-1k-requests analysis, failure recovery (retries/circuit-breakers/DLQ), and written architecture trade-offs.

## Standard Project Specification Checklist
- **Requirements & Data Flow:** Inputs, outputs, SLAs, and component diagram.
- **Testing Strategy:** Unit, integration, regression/eval gate, and failure-injection tests.
- **Security & Failure Scenarios:** Threat boundaries (SSRF, injection, tenant leak) and degraded-mode behavior.
- **Evaluation Rubric:** Quantitative pass/fail thresholds (distinct from mere code completion).

# P10 - Capstone: Document Intelligence Platform

**Level:** Expert | **Depends on:** P05, P09 (and everything before)

## Goal
An enterprise-style platform where users upload documents (PDFs, scans, images, spreadsheets), get structured extraction, ask questions, and run agent workflows - deployed on Kubernetes with full MLOps.

## System architecture
```mermaid
flowchart TB
    UI[Web UI Next.js] --> GW[API Gateway + Auth OIDC]
    GW --> API[Core API FastAPI]
    API --> UP[Upload service] --> S3[(Object storage)]
    UP --> Q[(Queue)]
    Q --> ING[Ingestion workers]
    ING --> LAY[Layout + OCR service<br/>P04/P05]
    ING --> VLM[VLM extraction]
    ING --> EMB[Embedding service]
    EMB --> VDB[(Qdrant)]
    ING --> PG[(Postgres: metadata, jobs, tenants)]
    API --> AG[Agent service P07]
    AG --> RAG[RAG service P03/P05]
    AG --> SQL[SQL / MCP tools]
    AG --> LLM[LLM gateway]
    LLM --> V[vLLM: fine-tuned model P06]
    LLM --> H[Hosted API fallback]
    API --> GR[Guardrails + PII]
    OBS[Prometheus, Grafana, Langfuse, Loki] -.-> API
    OBS -.-> AG
    OBS -.-> ING
    CICD[CI/CD + Argo CD + Terraform] -.-> K8S[Kubernetes]
```

## Functional requirements
- Multi-tenant auth (OIDC), RBAC, per-document ACL
- Upload, async processing with status, re-processing on version change
- Extraction templates (invoice, contract, report) to JSON with confidence + human-review queue
- Q&A with page/box citations; cross-document questions; summarisation
- Agent actions (export to CSV, create ticket) with approvals
- Feedback capture (thumbs, corrections) flowing into eval datasets

## Non-functional requirements
- SLOs: p95 query < 6 s (streaming TTFT < 2 s), ingestion throughput target, 99.5% availability
- Cost dashboard per tenant; budgets and rate limits
- Security: threat model, PII redaction, encryption at rest/in transit, audit log
- Reproducible deploy: Terraform + Helm + Argo CD; one-command dev env (Compose/kind)
- Test pyramid + eval gate + load test + chaos test

## Milestones
```mermaid
flowchart LR
    M1[M1 Core API + auth + upload] --> M2[M2 Ingestion + OCR + index]
    M2 --> M3[M3 RAG Q&A + citations]
    M3 --> M4[M4 Extraction + review queue]
    M4 --> M5[M5 Agent + MCP tools]
    M5 --> M6[M6 K8s + GitOps + autoscaling]
    M6 --> M7[M7 Observability + eval gate + security]
    M7 --> M8[M8 Load/chaos tests + docs + demo video]
```

## Deliverables
- [ ] Public repo + architecture doc + ADRs (architecture decision records)
- [ ] Demo video (5 min) and live URL or reproducible local setup
- [ ] Eval report, cost report, threat model, runbooks
- [ ] Blog post: "What I learned building it"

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

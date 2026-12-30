# P05 - Multimodal Document RAG

**Level:** Intermediate to Advanced | **Depends on:** P03, P04 | **Feeds:** P10

## Goal
Answer questions over documents with tables, charts, scans and images (invoices, financial reports, manuals).

## Architecture
```mermaid
flowchart TB
    DOC[PDF / scan] --> LAY[Layout detection]
    LAY --> TXT[Text blocks]
    LAY --> TBL[Tables to markdown]
    LAY --> FIG[Figures/charts]
    LAY --> OCR[OCR for scans]
    FIG --> CAP[VLM captions + data extraction]
    TXT --> IDX1[(Text index)]
    TBL --> IDX1
    CAP --> IDX1
    DOC --> PGIMG[Page images] --> CP[ColPali embeddings] --> IDX2[(Page-image index)]
    Q[Question] --> RT[Router]
    RT --> IDX1
    RT --> IDX2
    IDX1 --> VLM[VLM / LLM answer]
    IDX2 --> VLM
    VLM --> ANS[Answer + page + bbox citation]
```

## Requirements
- Compare three strategies on the same eval set: (a) OCR+text RAG, (b) caption-and-embed, (c) ColPali page retrieval
- Structured extraction mode: invoice to Pydantic JSON with confidence and validation
- Bounding-box/page highlight citations in the UI
- Eval: 100 questions (30% table/chart-dependent); report per-type accuracy
- Cost/latency comparison of the strategies

## Deliverables / Done when
- [ ] Comparison table and recommendation memo
- [ ] Field-level F1 for extraction
- [ ] Demo UI with page-image citations

## Skills practised
OCR, layout, VLMs, multi-vector retrieval, routing, multimodal evaluation.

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

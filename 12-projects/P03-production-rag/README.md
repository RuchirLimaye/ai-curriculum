# P03 - Production-Grade RAG

**Level:** Intermediate | **Depends on:** P02 | **Feeds:** P05, P07, P08

## Goal
Upgrade P02 into a measurable, observable, multi-tenant RAG service.

## Architecture
```mermaid
flowchart TB
    subgraph Ingest
        S[(S3 / MinIO)] --> W[Celery worker]
        W --> PA[Parse] --> CK[Chunk + contextual headers] --> EM[Embed batch]
        EM --> QD[(Qdrant: dense+sparse)]
        W --> PG[(Postgres: docs, versions, jobs)]
    end
    subgraph Serve
        API[FastAPI] --> AUTH[Auth + tenant ACL]
        API --> RW[Query rewrite]
        RW --> HY[Hybrid retrieval + RRF]
        QD --> HY
        HY --> RR[Reranker]
        RR --> GEN[LLM via LiteLLM gateway]
        GEN --> OUT[Answer + citations]
        API --> RC[(Redis semantic cache)]
        API --> LF[Langfuse traces]
    end
```

## Requirements
- Async ingestion with incremental updates (hash-based) and deletes
- Hybrid search (dense + BM25/sparse) + reranker; metadata/ACL filter
- Query rewriting using chat history
- Eval harness: 100+ question golden set, RAGAS metrics, ablation table
- Tracing with Langfuse; cost and latency dashboard
- Semantic cache + rate limit (Redis)
- CI job running eval; fails if metrics drop

## Deliverables / Done when
- [ ] Ablation chart (recall@k, faithfulness) across 4+ configs
- [ ] Per-tenant isolation tests pass
- [ ] p95 latency and cost/query documented

## Skills practised
Hybrid search, reranking, evaluation, observability, caching, queues, multi-tenancy.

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

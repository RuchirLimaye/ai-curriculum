# P02 - Basic RAG over PDFs

**Level:** Beginner | **Depends on:** P01 | **Feeds:** P03, P06

## Goal
Chat with a set of PDFs and return answers with citations.

## Architecture
```mermaid
flowchart LR
    PDF[PDFs] --> PARSE[PyMuPDF / Docling]
    PARSE --> CH[Chunk 800 tok, 100 overlap]
    CH --> EMB[Embedding model]
    EMB --> VDB[(Chroma / Qdrant)]
    Q[Question] --> QE[Embed]
    QE --> VDB
    VDB --> CTX[Top-5 chunks]
    CTX --> LLM[LLM API]
    LLM --> A[Answer + page citations]
```

## Requirements
- Ingestion CLI + `POST /v1/ask` endpoint (reuse P01 skeleton and Docker setup)
- Metadata: file, page, section; citations in the answer
- Prompt: answer only from context; say "I don't know" otherwise
- Streaming response (SSE)
- Minimal UI (Streamlit/Gradio) optional
- Write the pipeline once with a framework (LangChain/LlamaIndex) **and** once in plain Python to see what is abstracted

## Eval (small)
20 hand-written Q&A pairs; measure hit rate@5 and manual correctness.

## Deliverables / Done when
- [ ] Compose stack: api + vector DB
- [ ] README with eval table
- [ ] Notes: what failed (tables? acronyms?) to motivate P03

## Skills practised
Parsing, chunking, embeddings, vector search, prompting, streaming.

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

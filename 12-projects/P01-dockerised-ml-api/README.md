# P01 - Dockerised ML Inference API

**Level:** Beginner | **Depends on:** none | **Feeds:** P02, P04

## Goal
Wrap a model (sentiment classifier or image classifier from Hugging Face) as a production-style REST service in Docker.

## Architecture
```mermaid
flowchart LR
    C[curl / Swagger UI] --> N[Nginx optional]
    N --> API[FastAPI + uvicorn]
    API --> M[Model loaded at startup]
    API --> L[Structured logs]
    API --> H[/healthz /readyz /metrics/]
```

## Requirements
- `POST /v1/predict`, `POST /v1/predict/batch`, `GET /healthz`, `GET /readyz`, `GET /metrics`
- Pydantic request/response schemas, input size limits, API-key auth
- Model loaded once in lifespan; async endpoint with threadpool for CPU work
- Multi-stage Dockerfile, non-root user, HEALTHCHECK, image < 500 MB
- `docker-compose.yml` with the API and a Prometheus scrape (optional)
- Tests: unit (pytest), API (httpx), load test (Locust)

## Stretch
- ONNX Runtime export and latency comparison
- GitHub Actions: test + build + push to GHCR

## Deliverables / Done when
- [ ] `docker compose up` serves predictions
- [ ] p95 latency report at 1, 10, 50 concurrent users
- [ ] Trivy scan clean (or documented)

## Skills practised
FastAPI, Pydantic, Docker, testing, logging, load testing.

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

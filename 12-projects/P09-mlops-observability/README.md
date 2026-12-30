# P09 - MLOps, CI/CD and Observability

**Level:** Advanced | **Depends on:** P07, P08 | **Feeds:** P10

## Goal
Add the operational layer: automated pipelines, versioning, monitoring, security gates and feedback loops.

## Architecture
```mermaid
flowchart LR
    GIT[GitHub] --> CI[GitHub Actions]
    CI --> T[Tests + lint]
    CI --> EV[Eval gate: RAGAS / promptfoo]
    CI --> SEC[Trivy, gitleaks, pip-audit]
    CI --> IMG[(Registry)]
    IMG --> ARGO[Argo CD] --> K8S[Cluster]
    K8S --> PROM[Prometheus] --> GRAF[Grafana + Alertmanager]
    K8S --> LF[Langfuse]
    K8S --> EVD[Evidently drift]
    LF --> FB[Feedback to new eval cases]
    FB --> EV
    MLF[MLflow registry] --> K8S
    DVC[DVC data versions] --> MLF
```

## Requirements
- CI: lint, type-check, tests, eval regression gate, image build, scan, push; OIDC to cloud
- CD: staging auto-deploy, prod with approval + canary + auto-rollback on SLO burn
- MLflow tracking + registry; DVC for datasets/index snapshots
- Prompt/version registry (Langfuse) with rollout
- Dashboards: RED metrics, GPU, token cost, retrieval health, quality scores
- Alerts + runbooks (provider outage, cost spike, latency)
- Drift report job (Evidently) for embeddings and vision inputs
- Security: threat model, secrets in Vault/External Secrets, SBOM

## Deliverables / Done when
- [ ] A bad prompt change is blocked by CI eval gate (demonstrate)
- [ ] Auto-rollback triggered by a synthetic regression (demonstrate)
- [ ] Runbook docs and one game-day write-up

## Skills practised
CI/CD, MLOps, monitoring, drift, security, incident response.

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

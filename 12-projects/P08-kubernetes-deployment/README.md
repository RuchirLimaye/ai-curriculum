# P08 - Kubernetes Platform Deployment

**Level:** Advanced | **Depends on:** P03, P04, P06 | **Feeds:** P09, P10

## Goal
Deploy RAG, vision and LLM services to Kubernetes with proper scaling, networking, storage and GitOps.

## Target architecture
```mermaid
flowchart TB
    U[Users] --> ING[Ingress + TLS cert-manager]
    ING --> RAG[rag-api Deployment + HPA]
    ING --> VIS[vision-api Deployment]
    ING --> AG[agent-api]
    RAG --> QD[(Qdrant StatefulSet + PVC)]
    RAG --> PG[(Postgres - CloudNativePG)]
    RAG --> RD[(Redis)]
    RAG --> LLM[vLLM Deployment<br/>GPU node pool]
    VIS --> TRT[Triton / GPU pod]
    WRK[Ingest workers + KEDA on queue] --> RD
    WRK --> QD
    PROM[Prometheus + Grafana + Loki] -.-> RAG
    PROM -.-> LLM
    ARGO[Argo CD] -.-> ING
```

## Steps
1. **kind/k3d**: raw manifests for the API + Qdrant; probes, requests/limits, ConfigMap/Secret.
2. Package with **Helm** (values for dev/prod) or Kustomize overlays.
3. Ingress + TLS; SSE-friendly timeouts.
4. **HPA** on CPU and custom metric; **KEDA** on queue depth for workers.
5. Move to managed cluster (EKS/GKE/AKS) via **Terraform**; add GPU node pool with taints.
6. vLLM on GPU with PVC model cache and long startupProbe.
7. **Argo CD** app-of-apps from a Git repo; progressive rollout with Argo Rollouts (canary).
8. NetworkPolicies, RBAC, Pod Security, External Secrets.
9. Chaos test: kill pods/nodes, verify recovery; load test to trigger autoscaling.

## Deliverables / Done when
- [ ] `terraform apply` + Argo sync brings up everything
- [ ] Zero-downtime rollout and rollback demonstrated
- [ ] Autoscaling graph under load; cost estimate per day
- [ ] Teardown script (avoid cloud bills!)

## Skills practised
Kubernetes, Helm, GitOps, Terraform, GPU scheduling, autoscaling, security.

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

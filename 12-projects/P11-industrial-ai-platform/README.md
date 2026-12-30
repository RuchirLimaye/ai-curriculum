# P11 - Industrial AI Video & Document Intelligence Platform

**Level:** Expert Capstone | **Tracks:** `05`, `06`, `07`, `08`, `09`, `10`, `11`

## 1. Requirements
Build an integrated multi-stream industrial AI platform combining real-time computer vision, temporal event tracking, multimodal VLM explanations, technical-manual RAG, and production backend/MLOps/security controls:
1. **RTSP Camera Ingestion & Multiple Video Streams** (bounded frame buffers, reconnect handling).
2. **Object Detection & Multi-Object Tracking** (YOLO/RT-DETR + ByteTrack/Kalman+Hungarian).
3. **Temporal Event Detection** (k-of-n hysteresis, zone intrusion / PPE / defect events).
4. **Backend APIs & Database Storage** (FastAPI, Postgres/SQLite event & alert store, Redis Streams).
5. **RAG over Technical Documents** (hybrid BM25 + dense retrieval over SOPs/maintenance manuals with citations).
6. **VLM-Based Explanations** (crops + context sent to VLM to explain detected anomalies with grounding).
7. **Authentication & Security** (JWT/OIDC, RBAC, tenant isolation, PII/secret redaction).
8. **Monitoring & GPU-Accelerated Inference** (ONNX/TensorRT/DeepStream NVMM, RED metrics, GPU utilization).
9. **Docker Deployment & Performance Benchmarking** (multi-stage Compose, p50/p95 FPS & latency benchmarks).

## 2. Architecture & Data Flow
```mermaid
flowchart LR
    RTSP[RTSP Cameras] --> ING[Stream Ingest / DeepStream]
    ING --> DET[Object Detector + Tracker]
    DET --> EVT[Temporal Event Engine]
    EVT --> DB[(Postgres / Event Store)]
    EVT --> VLM[VLM Anomaly Explainer]
    DOCS[SOP Manuals] --> RAG[Hybrid RAG Engine]
    VLM --> API[FastAPI Gateway + Auth]
    RAG --> API
    DB --> API
    API --> OBS[Prometheus / OTel]
```

## 3. Component Explanation & Implementation Steps
1. Implement stream ingestion & frame sampling (`08-computer-vision/10-video-analytics`).
2. Integrate detector + Kalman/Hungarian tracker (`08-computer-vision/04`, `05`).
3. Add temporal hysteresis event detector persisting alerts to DB (`09-apis-backend/07`).
4. Connect SOP RAG pipeline (`07-rag/02`) and VLM explanation adapter (`08-computer-vision/09`).
5. Wrap in FastAPI with OAuth2/RBAC (`11-security-governance/02`), Docker Compose (`10-devops-mlops/02`), and Prometheus metrics (`10-devops-mlops/05`).

## 4. Testing, Performance Criteria, Security & Failure Scenarios
- **Testing:** Unit tests for tracker/hysteresis/RAG/auth; integration tests with synthetic frames & mock VLM/LLM.
- **Performance:** >= 25 FPS per stream (GPU/TRT) or deterministic CPU benchmark; RAG retrieval p95 < 150 ms.
- **Security:** RTSP credential redaction in logs, strict tenant isolation on camera feeds and SOP docs, non-root containers.
- **Failure Scenarios:** Camera disconnect (exponential backoff), GPU OOM/overload (frame drop backpressure), VLM timeout (fallback to rule-based alert).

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

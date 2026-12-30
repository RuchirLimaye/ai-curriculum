# P04 - Vision Detection Service

**Level:** Intermediate | **Depends on:** P01 | **Feeds:** P05, P08

## Goal
Train a custom object detector and serve it fast.

## Pipeline
```mermaid
flowchart LR
    D[Images] --> A[Annotate CVAT/Roboflow]
    A --> V[Version + split DVC]
    V --> T[Fine-tune YOLO]
    T --> E[Error analysis FiftyOne]
    E -->|more data| A
    T --> X[Export ONNX / TensorRT]
    X --> S[FastAPI / Triton]
    S --> C[Client: image, video, RTSP]
    S --> M[Metrics + drift stats]
```

## Requirements
- Choose a domain (PPE detection, retail shelf, defect detection, license plates with privacy care)
- 500-2000 images, 3-10 classes; track runs in MLflow/W&B
- Report mAP@0.5 and mAP@0.5:0.95, per-class PR curves, confusion matrix
- Export to ONNX/TensorRT; benchmark FPS (PyTorch vs ONNX vs TRT, FP32 vs FP16)
- API: `POST /v1/detect` (image), `POST /v1/detect/batch`, optional video/RTSP worker
- GPU Dockerfile + CPU fallback image
- Dynamic batching (Triton or own micro-batcher)
- Log confidence and image stats for drift monitoring

## Deliverables / Done when
- [ ] Benchmark table and charts
- [ ] Error analysis doc with top 10 failure types and fixes
- [ ] Docker image runs on GPU and CPU

## Skills practised
CV training, evaluation, export/optimisation, serving, GPU containers, data versioning.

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

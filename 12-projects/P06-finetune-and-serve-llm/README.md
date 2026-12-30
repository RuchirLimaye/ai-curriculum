# P06 - Fine-Tune and Serve an LLM

**Level:** Intermediate to Advanced | **Depends on:** P02 | **Feeds:** P07, P08

## Goal
Adapt a small open model to a specific task/format, evaluate it honestly, quantise and serve it.

## Pipeline
```mermaid
flowchart LR
    DATA[Build dataset<br/>real + synthetic] --> CLEAN[Dedupe, filter, split]
    CLEAN --> SFT[QLoRA SFT<br/>TRL / Unsloth]
    SFT --> DPO[Optional DPO]
    DPO --> EVAL[Eval vs base + API baseline]
    EVAL --> MERGE[Merge adapter]
    MERGE --> QUANT[AWQ / GGUF]
    QUANT --> VLLM[vLLM server<br/>OpenAI-compatible]
    VLLM --> BENCH[Benchmark TTFT, tokens/s]
```

## Requirements
- Pick a task where fine-tuning is justified (strict JSON extraction, domain tone, SQL generation, classification)
- Dataset 1k-10k examples with train/val/test; document provenance and licence
- Track runs (MLflow/W&B); compare ranks/LR; check catastrophic forgetting
- Eval vs: base model with few-shot prompt, and a large hosted model; report quality, cost, latency
- Serve with vLLM in Docker (GPU); expose via LiteLLM; load test
- Model card published (HF Hub or internal)

## Deliverables / Done when
- [ ] Table: quality / cost per 1k requests / latency for 3 options
- [ ] Decision memo: when fine-tuning was or was not worth it
- [ ] Reproducible `make train` and `make serve`

## Skills practised
PEFT, TRL, data curation, evaluation, quantisation, vLLM, benchmarking.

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

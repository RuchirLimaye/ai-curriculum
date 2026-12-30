# Competency-Based Assessment Framework

> **Rule:** Reading notes or executing existing scripts does **not** grant competency. Every major technical area is evaluated across 4 progressive levels using the weighted rubric below.

## Assessment Weights
| Dimension | Weight |
|---|---:|
| Conceptual understanding | 20% |
| Mathematical understanding (where applicable) | 20% |
| Independent implementation | 25% |
| Experimentation & debugging | 15% |
| Practical application | 20% |

---

## Competency Levels

### LEVEL 1 — THEORY
- Explain core concepts, assumptions, and failure modes in your own words.
- Derive key mathematical identities/gradients where applicable.
- Compare competing approaches and state when NOT to use each.

### LEVEL 2 — IMPLEMENTATION
- Implement core algorithms independently in `implementation/` without consulting `solution/`.
- Write clean, typed, testable code handling empty, `NaN`/`Inf`, and invalid-dimension inputs.
- Debug silent failures (e.g., BGR/RGB swaps, data leakage, FP16 overflow).

### LEVEL 3 — EXPERIMENTATION
- Design controlled ablations (e.g., BM25 vs Dense vs RRF; LR/alpha sweeps).
- Interpret task-appropriate metrics (PR-AUC, ECE, nDCG@k, mAP@0.5:0.95, WER, p95 latency).
- Diagnose bottlenecks (compute-bound vs memory-bound, bias vs variance).

### LEVEL 4 — PRODUCTION ENGINEERING
- Architect decoupled systems (Ports & Adapters, Outbox, Sagas, ACL pre-filtering).
- Containerize, secure (OIDC/RBAC, SSRF/PII guards, non-root), and deploy with healthchecks.
- Monitor RED/USE metrics, token cost, and drift; execute rollback and recovery runbooks.

---

## Technical Area Checklists

- [ ] **Mathematics & Classical ML (`02`, `03`):** L1–L3 verified across LinAlg, Calc/VJP, Prob/Stats, Optimization, Info Theory, Time-Series, XAI, Calibration.
- [ ] **Deep Learning (`04`):** L1–L3 verified across Backprop, Norm/Init, CNN, Attention, Transformers (RoPE/GQA/MoE), Distributed Training, Compression.
- [ ] **Data & Backend (`05`, `09`):** L1–L4 verified across SQL/ACID, Caching, Parquet/Lakehouse, Streaming, Active Learning, FastAPI, Clean Arch, Sagas.
- [ ] **GenAI, RAG & Speech (`06`, `07`, `15`):** L1–L4 verified across Tokenization, Serving/KV-cache, Fine-tuning, Agents/MCP, Eval calibration, BM25/Hybrid RAG, Audio/ASR/VAD.
- [ ] **Vision, Robotics, DevOps & Security (`08`, `10`, `11`, `16`):** L1–L4 verified across Geometry, Detection/Tracking, VLMs, Video/DeepStream, Docker/K8s/GPU, AppSec/Auth/Supply-Chain, Robotics Sim.

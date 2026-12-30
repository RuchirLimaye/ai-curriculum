# Interview Prep: Questions You Should Be Able to Answer

## RAG
- How do you choose chunk size and overlap? How would you test it?
- Dense vs sparse vs hybrid; what is RRF?
- Why rerank? Cross-encoder vs bi-encoder?
- How do you evaluate retrieval separately from generation?
- How do you handle tables, scans, multi-hop questions, stale data, access control?
- How do you migrate to a new embedding model without downtime?
- Explain HNSW and its parameters.

## LLM / GenAI
- Temperature vs top-p; why non-determinism; how to test LLM apps?
- When to prompt, RAG, fine-tune, or distil?
- LoRA vs QLoRA; what are rank and alpha? Catastrophic forgetting?
- What are KV cache, continuous batching, PagedAttention?
- How do you reduce hallucinations? How do you cut cost by 50%?
- Prompt injection: direct vs indirect; defence in depth.
- Design an agent that books meetings safely.

## Vision
- mAP, IoU, NMS; handling class imbalance and small objects
- Export and optimise a detector for edge/GPU; INT8 calibration
- OCR vs VLM for document extraction trade-offs
- CLIP: how does zero-shot classification work?

## APIs
- Sync vs async endpoints in FastAPI; blocking pitfalls
- SSE vs WebSocket vs gRPC streaming
- Idempotency, retries, rate limiting, pagination
- Design an async document-processing API

## Docker / Kubernetes
- CMD vs ENTRYPOINT; image layers and caching; multi-stage builds
- Pod vs Deployment vs StatefulSet; readiness vs liveness vs startup probes
- Requests vs limits; what causes OOMKilled / Pending / CrashLoopBackOff?
- How do you schedule and autoscale GPU workloads?
- Rolling vs canary vs blue-green; how to roll back?
- How do you serve a 70B model on Kubernetes?

## MLOps / Ops
- What do you monitor for an LLM app? How do you detect drift?
- How do you version prompts, indexes, models, datasets?
- Describe your CI pipeline for an LLM service
- Handle an LLM provider outage

## System design prompts
1. Enterprise chatbot over 10M documents with per-user permissions.
2. Real-time video analytics for 500 cameras.
3. Invoice processing pipeline with 99% field accuracy and human review.
4. Multi-tenant LLM gateway with budgets and fallbacks.
5. Customer support agent with tool use and audit trail.

## Framework for design answers
```mermaid
flowchart LR
    A[Clarify requirements<br/>scale, latency, accuracy, privacy] --> B[Data flow + components]
    B --> C[Model / retrieval choices + trade-offs]
    C --> D[Eval strategy]
    D --> E[Deployment + scaling]
    E --> F[Monitoring + cost]
    F --> G[Security + failure modes]
```

## Behavioural
Prepare 5 stories: a measurable improvement from eval-driven iteration, a production incident, a trade-off decision, a disagreement resolved with data, a project you owned end to end.

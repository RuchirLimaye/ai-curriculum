# Quest 05: ML System Design (End-to-End Pipelines, Scaling & Cost)

> **Chapter:** AI Strategy & System Design · **XP:** 120 · **Time:** ~3 hours  
> **Sources:** `_sources/_converted/learnings/10_AI_System_Design.md` §1–10.

---

## 1. 🎯 The Hook: `ML Model ≠ ML System`

A Jupyter notebook model is <10% of a production AI system. Real systems wrap the model in **data pipelines, feature stores, caching, APIs, observability, fallbacks, and retraining loops**—while keeping GPU/API costs under control.

---

## 2. 🏗️ Reference Architectures

```mermaid
flowchart LR
    Q["User Query"] --> Cache{"Semantic / Exact<br/>Cache Hit?"}
    Cache -->|Yes| Out["Cached Response"]
    Cache -->|No| Emb["Embedding Model"]
    Emb --> VDB["Vector DB (ANN Search)"]
    VDB --> Ctx["Context Builder + Guardrails"]
    Ctx --> LLM["LLM / Model Serving"]
    LLM --> Mon["Observability + Feedback Log"]
    Mon --> Out
```

### Key System Patterns (from `10_AI_System_Design.md`)
- **RAG System:** Query $\to$ Preprocess $\to$ Embed $\to$ Vector DB (Top-$K$ ANN) $\to$ Context Builder $\to$ LLM. Key levers: chunk size, similarity metric, context ordering, embedding cache.
- **Chatbot System:** User $\to$ Intent Detection $\to$ Optional Retriever / Tool Calls $\to$ LLM $\to$ Post-processing/Guardrails + Conversation Memory.
- **Recommendation System:** User Data $\to$ Feature Store $\to$ Candidate Retrieval $\to$ Ranking Model $\to$ Recommendations. Watch for **cold start** and **feedback loops**.
- **Batch vs. Real-Time:** Precompute batch predictions for overnight recommendations; use real-time REST/streaming APIs for interactive queries.

### Scaling & Cost Optimization
- **Data Parallelism vs. Model Parallelism:** Split *data* across GPUs when datasets are huge; split *model layers/tensors* across GPUs when the model doesn't fit on one GPU.
- **4 Cost Levers:** (1) **Caching** (exact + semantic), (2) **Model Routing / Distillation** (send easy queries to small models), (3) **Token Optimization** (trim bloated prompts), (4) **Batching** (amortize GPU overhead).
- **4 Design Principles:** Modularity, Scalability, Observability (logs/latency/drift), and Reliability (timeouts + graceful fallbacks).

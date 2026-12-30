# Quest 05: ML System Design — 3 End-to-End Drills, Scaling & Cost Levers

> **Chapter:** AI Strategy & System Design · **XP:** 120 · **Time:** ~3.5 hours  
> **Sources:** `_sources/_converted/learnings/10_AI_System_Design.md` (§1–10).

---

## 1. 🎯 The Hook: `ML Model ≠ ML System`

A Jupyter notebook model is less than 10% of a production AI system. Real systems wrap the model in **data pipelines, feature stores, semantic caches, guardrails, observability, fallbacks, and retraining loops**—while keeping GPU and API bills under control.

---

## 2. 🏗️ 3 End-to-End ML System Design Drills

### Drill 1 — Production RAG System
```mermaid
flowchart LR
    Q["User Query"] --> Cache{"Exact / Semantic<br/>Cache Hit?"}
    Cache -->|Yes| Out["Cached Answer"]
    Cache -->|No| Emb["Embedding Model"]
    Emb --> VDB["Vector DB (ANN Top-K)"]
    VDB --> Ctx["Context Builder + Citations"]
    Ctx --> LLM["LLM Serving + Guardrails"]
    LLM --> Log["Observability & Feedback"]
    Log --> Out
```
- **Key Levers:** Chunk size & overlap, hybrid search (dense + BM25), Top-$K$ reranking, and context ordering (put highest-relevance chunks at the start/end to avoid *"lost in the middle"*).
- **Bottlenecks & Fixes:** Retrieval latency & embedding cost $\to$ precompute document chunks and cache query embeddings.

### Drill 2 — Multi-Turn Enterprise Chatbot
- **Pipeline:** `User` $\to$ `Intent / Safety Router` $\to$ `Optional Retriever or Tool APIs` $\to$ `LLM` $\to$ `Post-processing (JSON schema + PII filter)` $\to$ `Response`.
- **Enhancements:** Sliding-window or summarized **conversation memory**, strict **tool allow-lists**, and structured output validation with automatic retry on parse failure.

### Drill 3 — Large-Scale Recommendation Engine
- **Two-Stage Funnel:** `User + Context` $\to$ `Feature Store` $\to$ **Stage 1: Candidate Retrieval** (fast ANN / collaborative filtering narrows millions $\to$ 500 items in <10 ms) $\to$ **Stage 2: Ranking Model** (heavy GBDT/neural ranker scores top 500 $\to$ 10).
- **Real Challenges:** **Cold start** (new users/items $\to$ fall back to content-based features & popularity), **feedback loops** (only showing what's clicked $\to$ inject controlled exploration), and **batch vs. real-time** split (precompute overnight batch embeddings, score real-time session clicks).

---

## 3. ⚡ Scaling, Cost Optimization & Design Principles

### Distributed Training: Data Parallelism vs. Model Parallelism
| Strategy | How It Splits Work | Best Used When |
|---|---|---|
| **Data Parallelism (DDP)** | Replicates model on every GPU; splits data batches | Model fits on 1 GPU, dataset is huge |
| **Model / Tensor / FSDP Parallelism** | Splits model layers/tensors/optimizer states across GPUs | Model is too large for a single GPU's VRAM |

### 4 Cost Optimization Levers
1. **Caching:** Exact-match and semantic similarity caches eliminate repeat LLM calls.
2. **Model Routing & Distillation:** Route 80% of easy queries to a fast distilled 8B model; escalate only hard queries to a frontier model.
3. **Token Optimization:** Trim bloated system prompts, compress retrieved chunks, and cap `max_tokens`.
4. **Batch Processing:** Group offline/async requests to saturate GPU tensor cores.

### 4 Non-Negotiable Design Principles
- **Modularity:** Decouple retrieval, model serving, and API gateway so you can swap LLMs without rewriting business logic.
- **Scalability:** Design stateless serving workers behind load balancers from day one.
- **Observability:** Log latency (`p50`/`p95`/`p99`), token spend, retrieval scores, and data/concept drift.
- **Reliability:** Enforce timeouts, circuit breakers, and graceful fallbacks on every external model call.

---

## 4. 💥 Break It!

1. **No Candidate Retrieval Stage:** You run your heavy neural ranker directly over 10 million catalog items per request. What happens to `p99` latency?
2. **Uncached Static Prompts:** Every request recomputes the same 4,000-token system prompt + policy doc without prefix/semantic caching. What happens to your monthly token bill?
3. **Silent Drift:** Upstream mobile app changes `"USD"` to `"cents"`, and your feature pipeline has no schema/distribution check. Why does conversion tank before anyone notices?

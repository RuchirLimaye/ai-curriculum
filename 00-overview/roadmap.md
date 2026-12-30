# Roadmap

## Phases

```mermaid
flowchart TD
    PA[Phase A: Foundations<br/>OS, networking, Git, Python, NumPy/pandas, SWE] --> PM[Phase B: Math for AI<br/>Linear algebra, calculus, probability, optimization]
    PM --> PML[Phase C: Classical ML<br/>Regression, trees, evaluation, feature eng, XAI]
    PML --> PDL[Phase D: Deep Learning<br/>NNs, backprop, CNNs, attention, Transformers]
    PA --> PDE[Phase E: Data Systems<br/>SQL, NoSQL, Parquet/DuckDB, pipelines, docs]
    PDE --> P1[Phase F: Serving & APIs<br/>FastAPI, REST, Docker]
    PDL --> P2[Phase G: GenAI & RAG<br/>LLM APIs, prompting, RAG, eval, fine-tuning, agents]
    PDL --> P3[Phase H: Computer Vision<br/>Detection, segmentation, OCR, VLMs]
    P1 --> P5[Phase I: Platform & Operate<br/>Kubernetes, CI/CD, MLOps, observability, security]
    P2 --> P5
    P3 --> P5
    P5 --> P7[Phase J: Capstone<br/>End-to-end production AI system]
```

## Phase detail

| Phase | Topics | Docs | Projects |
|---|---|---|---|
| A | Systems/OS, networking, Git/shell, Python, scientific computing, SWE | `01-foundations` (`01`–`06`) | `12-projects/00-mini-projects` |
| B | Linear algebra, calculus, probability, statistics, optimization, info theory, numerical computing | `02-mathematics-for-ai` (`01`–`08`) | Arcade A1 |
| C | ML fundamentals, regression, classification, trees, clustering, evaluation, feature eng, XAI | `03-classical-ml` (`01`–`13`) | Arcade A2–A3 |
| D | NNs, backprop, optimization, CNNs, RNNs, attention, Transformers, PyTorch, compression | `04-deep-learning` (`01`–`10`) | Arcade A4–A5 |
| E | SQL, Postgres/pgvector, Redis, Parquet/DuckDB, pipelines, document processing, quality | `05-data-engineering` (`01`–`08`) | `DMP` mini-projects |
| F | HTTP/REST, FastAPI, async, Docker | `09-apis-backend`, `10-devops-mlops/02-docker` | `P01` |
| G | LLM fundamentals, prompting, serving, fine-tuning, agents/MCP, RAG, evaluation | `06-genai-llm`, `07-rag` | `P02`, `P03`, `P05`–`P07` |
| H | CV, detection, segmentation, OCR, VLMs, TensorRT | `08-computer-vision` (`01`–`12`) | `P04` |
| I | Kubernetes, CI/CD, Terraform, MLOps, monitoring, security & governance | `10-devops-mlops`, `11-security-governance` | `P08`, `P09` |
| J | Full integration capstone | all | `P10`, `P11` |

## Typical production AI system (what you must be able to draw)

```mermaid
flowchart LR
    U[User / Client] --> GW[API Gateway / Ingress]
    GW --> API[FastAPI Service]
    API --> AUTH[Auth / Rate limit]
    API --> CACHE[(Redis cache)]
    API --> ORCH[Orchestrator<br/>LangGraph / custom]
    ORCH --> RET[Retriever]
    RET --> VDB[(Vector DB)]
    RET --> RR[Reranker]
    ORCH --> LLM[LLM<br/>API or vLLM]
    ORCH --> VIS[Vision service<br/>YOLO / OCR / VLM]
    ORCH --> TOOLS[Tools / MCP servers]
    API --> Q[Queue<br/>Celery / Kafka]
    Q --> WRK[Workers: ingestion, batch]
    WRK --> OBJ[(Object storage S3)]
    WRK --> VDB
    API --> OBS[Observability<br/>Prometheus, Grafana, Langfuse, OTel]
    ORCH --> GR[Guardrails]
    CI[CI/CD] --> REG[Container registry] --> K8S[Kubernetes]
```

## Request lifecycle for a RAG query

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant R as Retriever
    participant V as Vector DB
    participant K as Reranker
    participant L as LLM
    C->>A: POST /query
    A->>A: auth, validate, guardrails (input)
    A->>R: rewrite query + retrieve
    R->>V: hybrid search (dense + BM25)
    V-->>R: top-k chunks
    R->>K: rerank
    K-->>A: top-n chunks
    A->>L: prompt = system + context + question
    L-->>A: streamed answer + citations
    A->>A: guardrails (output), log trace
    A-->>C: SSE stream
```

# Roadmap

## Phases

```mermaid
flowchart TD
    PA[Phase A: Absolute basics<br/>terminal, Linux, shell, Git, networking] --> PB
    PB[Phase B: Python and data stack<br/>Python, NumPy, pandas, Jupyter] --> P0
    P0[Phase 0: Engineering base<br/>typing, testing, async, packaging, ML basics] --> P1
    P0 --> PD[Phase D: Data systems<br/>SQL, NoSQL, storage, pipelines, documents, quality]
    PD --> P1
    P1[Phase 1: Serving basics<br/>FastAPI, REST, Docker] --> P2
    P2[Phase 2: GenAI core<br/>LLM APIs, prompting, RAG v1] --> P3
    P3[Phase 3: Vision<br/>Detection, OCR, VLMs] --> P4
    P4[Phase 4: Advanced GenAI<br/>Advanced RAG, fine-tuning, agents, eval] --> P5
    P5[Phase 5: Platform<br/>Kubernetes, CI/CD, IaC, cloud] --> P6
    P6[Phase 6: Operate<br/>MLOps, observability, cost, security] --> P7
    P7[Phase 7: Capstone<br/>End-to-end document intelligence platform]
```

## Phase detail

| Phase | Topics | Docs | Projects |
|---|---|---|---|
| A | Terminal/OS, Linux, shell, Git/GitHub, networking | 01-foundations modules 01 to 05 | MP1 to MP5 |
| B | Python, NumPy, pandas, Jupyter | 01-foundations modules 06, 07 | MP6, MP7 |
| 0 | Python engineering (typing, tests, async), ML/DL/math | 01-foundations modules 08, 09 | MP8, MP9 |
| D | SQL, Postgres/pgvector, Redis, Parquet/DuckDB, orchestration, document processing, dataset quality | 02-data modules 01 to 06 | DMP1 to DMP6 |
| 1 | REST, FastAPI, Docker | 06-apis-backend, 07-devops-mlops/docker | P01 |
| 2 | LLM APIs, prompting, embeddings, RAG | 03-genai-llm, 04-rag | P02 |
| 3 | CV, OCR, VLMs | 05-vision | P04 |
| 4 | Advanced RAG, eval, fine-tuning, agents | 04-rag, 03-genai-llm | P03, P05, P06, P07 |
| 5 | Kubernetes, CI/CD, Terraform, cloud | 07-devops-mlops | P08 |
| 6 | MLOps, monitoring, security | 07, 08 | P09 |
| 7 | Integration | all | P10 |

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

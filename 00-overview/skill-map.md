# Skill Map

```mermaid
mindmap
  root((AI Engineer))
    Foundations
      Python
        typing, pydantic
        asyncio
        testing pytest
        packaging uv/poetry
      Linux and Shell
      Git and GitHub
      ML and DL
        PyTorch
        scikit-learn
        Transformers
    Data
      SQL
      NoSQL
      Pipelines
        Airflow / Prefect
        Spark
      Parsing
        PDF, OCR
        HTML, DOCX
    GenAI
      LLM APIs
      Prompting
      Fine-tuning
        LoRA / QLoRA
        DPO / RLHF
      Serving
        vLLM
        Ollama
        TGI
      Agents
        LangGraph
        MCP
        Tool calling
      Guardrails
    RAG
      Chunking
      Embeddings
      Vector DB
      Hybrid search
      Reranking
      Evaluation
    Vision
      CNN and ViT
      Detection YOLO
      Segmentation SAM
      OCR
      VLMs
      Multimodal RAG
    Backend
      REST
      FastAPI
      gRPC
      WebSockets / SSE
      Redis and queues
      Auth
    DevOps and MLOps
      Docker
      Kubernetes
      CI/CD
      Terraform
      Cloud
      MLflow / DVC
      Monitoring
    Security
      Prompt injection
      PII
      Secrets
      Compliance
```

## Skill depth by role (target level 0-4)

0 = unaware, 1 = aware, 2 = can use with docs, 3 = can build independently, 4 = can design / teach.

| Area | Data Scientist (typical) | AI Engineer (target) |
|---|---|---|
| Python for ML | 3 | 4 |
| Software engineering (tests, packaging, design) | 1-2 | 3 |
| SQL / data | 3 | 3 |
| Classical ML | 4 | 3 |
| Deep learning / PyTorch | 2-3 | 3 |
| LLM APIs & prompting | 1-2 | 4 |
| RAG | 1 | 4 |
| Fine-tuning | 1 | 3 |
| Computer Vision | 2 | 3 |
| REST/FastAPI | 1 | 4 |
| Docker | 1 | 4 |
| Kubernetes | 0 | 3 |
| CI/CD | 0-1 | 3 |
| Cloud (one provider) | 1 | 3 |
| MLOps / monitoring | 1 | 3 |
| Security for LLMs | 0 | 3 |

## Gap-analysis radar (fill your own values in progress-tracker)

```mermaid
quadrantChart
    title Learning priority
    x-axis Low effort --> High effort
    y-axis Low impact --> High impact
    quadrant-1 Plan carefully
    quadrant-2 Do first
    quadrant-3 Later
    quadrant-4 Quick wins
    FastAPI: [0.25, 0.9]
    Docker: [0.3, 0.92]
    Git and CI: [0.2, 0.7]
    RAG basics: [0.35, 0.95]
    RAG evaluation: [0.5, 0.85]
    Kubernetes: [0.8, 0.8]
    Terraform: [0.65, 0.5]
    Fine-tuning LoRA: [0.6, 0.7]
    vLLM serving: [0.55, 0.65]
    LangGraph agents: [0.5, 0.75]
    Monitoring: [0.55, 0.75]
    Spark: [0.7, 0.35]
    CUDA kernels: [0.95, 0.2]
```

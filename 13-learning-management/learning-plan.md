# Learning Plan

Order is by dependency, not calendar; spend as long as you need per phase. Each phase ends with a project as the exit criterion. Detailed data-systems modules and DMP1-DMP6 are in [02-data](../05-data-engineering/README.md).

For a practical read/build sequence after completing 00, 01, 02 and 06, use the [study guide](README.md) and [copy-ready prompts for remaining chapters](next-chapter-prompts.md).

```mermaid
flowchart LR
    S1[A Terminal, Linux, shell, Git, networking] --> S2[B Python + data stack] --> A[0 Engineering + ML base]
    A --> DA[Data systems: SQL, storage, pipelines, docs, quality] --> B[1 APIs + Docker] --> C[2 LLM + RAG v1] --> D[3 Vision]
    D --> E[4 Advanced GenAI] --> F[5 Kubernetes + Cloud] --> G[6 MLOps + Security] --> H[7 Capstone]
```

| Phase | Learn | Read docs | Exit project |
|---|---|---|---|
| A | Terminal/OS, Linux, shell scripting, Git/GitHub, networking | 01-foundations modules 01 to 05 | MP1 to MP5 |
| B | Python basics, NumPy, pandas, Jupyter | 01-foundations modules 06, 07 | MP6, MP7 |
| 0 | Typing, testing, async, packaging, ML/DL/math | 01-foundations modules 08, 09 | MP8, MP9 |
| D | SQL/Postgres, NoSQL/Redis, Parquet/DuckDB/object storage, orchestration, document parsing, data quality | 02-data/README.md (modules 01-06) | DMP1-DMP6 |
| 1 | HTTP/REST, FastAPI, async, streaming/files, auth/tenant isolation, SQLAlchemy/Alembic, Redis jobs, reliability/load testing, Docker/Compose | [06-apis-backend](../09-apis-backend/README.md), 07/docker | P01, AP9 capstone |
| 2 | LLM APIs, prompting, embeddings, RAG v1 | 03/llm-apis, 04/rag-pipeline, 02 | P02 |
| 3 | CV basics, YOLO, export | 05/cv | P04 |
| 4 | Advanced RAG, evals, fine-tuning, serving, agents, MCP, OCR/VLM | 04, 03, 05/ocr | P03, P05, P06, P07 |
| 5 | Kubernetes, Helm, CI/CD, IaC, cloud | 07 | P08 |
| 6 | MLOps, observability, security | 07, 08 | P09 |
| 7 | Integrate | all | P10 |

## Weekly rhythm (suggested)
- 40% building, 30% reading/docs, 20% evaluating and measuring, 10% writing notes/blog.
- One "teach-back": explain a concept in a short note each week.
- Keep a `TIL.md` of bugs and fixes.

## Learning principles
1. Build first, then read the theory that the bug forces you to learn.
2. Always have an eval before optimising.
3. Measure latency and cost from day one.
4. Prefer fewer tools used deeply over many tools used shallowly.
5. Read source code of the libraries you use (LangChain, vLLM, Qdrant clients).

## Certifications (optional, pick by target employer)
CKAD (Kubernetes), AWS Solutions Architect Associate / AI Practitioner, GCP Professional ML Engineer, Azure AI-102, Terraform Associate, NVIDIA DLI courses.

## Staying current
Follow model release notes, Hugging Face papers/trending, vLLM and LangGraph changelogs, MTEB / LMArena leaderboards, arXiv summaries; but re-run your own evals instead of trusting leaderboards.

# Role Comparison

| Aspect | Data Scientist | ML Engineer | AI Engineer (GenAI) | MLOps / Platform |
|---|---|---|---|---|
| Main output | Insights, models | Production models | LLM/RAG/Vision products | Infra, pipelines |
| Models | Train custom | Train + optimise | Mostly use/adapt foundation models | Serve and monitor |
| Key skills | Stats, ML, SQL | PyTorch, pipelines, serving | Prompting, RAG, agents, eval, APIs | K8s, CI/CD, IaC |
| Evaluation | Metrics, A/B | Offline + online metrics | LLM-as-judge, RAGAS, human eval | SLOs, drift |
| Deployment | Notebook / report | Service | Service + orchestration | Platform owner |

```mermaid
flowchart LR
    DS[Data Scientist] -->|+ software eng, APIs, Docker| MLE[ML Engineer]
    DS -->|+ LLMs, RAG, agents, eval| AIE[AI Engineer]
    MLE -->|+ K8s, IaC, observability| MLO[MLOps Engineer]
    AIE -->|+ K8s, serving, cost| MLO
```

## Daily work of an AI Engineer

- Turn a business problem into an LLM/RAG/Vision solution, with a measurable eval set.
- Build ingestion pipelines (parse, chunk, embed, index).
- Build APIs and orchestration, stream outputs, handle failures and retries.
- Containerise, deploy, monitor latency/cost/quality.
- Iterate with offline evals + production traces.
- Keep security (prompt injection, PII) and cost under control.

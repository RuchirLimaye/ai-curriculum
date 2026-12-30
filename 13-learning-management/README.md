# Study Guide: What to Read, Build and Finish Next

This guide assumes you have finished the learning materials in **00-overview, 01-foundations, 02-data and 06-apis-backend**. It lays out the next steps for turning the remaining AI Engineer roadmap into working knowledge and portfolio projects.

> “Done” can mean the course material is prepared, not necessarily mastered. Keep the tracker unchecked until you can explain and build the skill without copying the solution.

## Start here

1. Read this guide once, then keep [progress-tracker.md](progress-tracker.md), [mastery-matrix.md](mastery-matrix.md), [prerequisite-graph.md](prerequisite-graph.md), and [module-quality-matrix.md](module-quality-matrix.md) open.
2. All course tracks (**01–08**) are now expanded with detailed `notes.md`, `cheatsheet.md`, `worksheet.md`, `solutions.md`, `solutions_code.py`, and tested `mini-project/` labs. Study one module at a time and attempt the worksheet before opening solutions.
3. Begin the remaining tracks with [LLM APIs and prompting](../06-genai-llm/02-llm-apis-and-prompting/notes.md), then follow the dependency graph below into [09-projects](../12-projects/README.md).
4. After the chapter content is ready, follow the study loop below. Attempt the worksheet before opening solutions.
5. Before running or selecting a project, check [project readiness and usage](project-status.md): it separates tested mini-projects from P01–P10 briefs that still need implementation.

## Recommended learning order

The order is dependency-based. It revisits DevOps and security at the points where you need them rather than postponing them until the end.

```mermaid
flowchart TD
    DONE[Completed: foundations + data + APIs] --> G[03: LLM APIs, prompting, structured outputs, eval]
    G --> DOCKER[07: Docker basics]
    DOCKER --> P01[P01: Dockerised ML API]
    P01 --> R[04: RAG pipeline, vector search, evaluation]
    R --> P02[P02: basic RAG]
    P02 --> AR[04: advanced RAG]
    AR --> P03[P03: production RAG]
    P02 --> SERVE[03: model serving and fine-tuning]
    SERVE --> P06[P06: fine-tune and serve]
    P01 --> CV[05: CV fundamentals]
    CV --> P04[P04: vision service]
    P03 --> OCR[05: OCR, VLM and multimodal]
    P04 --> OCR
    OCR --> P05[P05: multimodal document RAG]
    SEC[08: security and responsible AI] --> AGENT[03: agents and MCP]
    P03 --> AGENT
    P06 --> AGENT
    AGENT --> P07[P07: agentic assistant]
    P03 --> K8S[07: Kubernetes]
    P04 --> K8S
    P06 --> K8S
    K8S --> P08[P08: Kubernetes deployment]
    P07 --> OPS[07: CI/CD, MLOps, observability, cloud]
    P08 --> OPS
    OPS --> P09[P09: MLOps and observability]
    P05 --> CAP[P10: document-intelligence capstone]
    P09 --> CAP
```

### Stage 1 — LLM foundation and a small deployment

**Read:**
1. [LLM APIs and prompting](../06-genai-llm/02-llm-apis-and-prompting/notes.md) — request/response basics, prompts, structured output, tool boundaries and evaluation.
2. [Docker](../10-devops-mlops/02-docker/notes.md) — images, reproducible environments, secrets/config and Compose.

**Build:** make a small typed LLM client behind an interface; test it with a fake/mock transport first. Then complete [P01](../12-projects/P01-dockerised-ml-api/README.md), using a deterministic local model or mock if you do not have a model API key.

**Exit check:** can send a request, validate structured output, handle timeout/retry safely, run the service in a container, and explain its resource/config boundaries.

### Stage 2 — Baseline RAG, then production RAG

**Read in order:** [RAG pipeline](../07-rag/02-rag-pipeline/notes.md) → [vector databases](../07-rag/03-vector-databases/notes.md) → [RAG evaluation](../07-rag/04-rag-evaluation/notes.md).

**Build:** [P02](../12-projects/P02-basic-rag/README.md) using DMP5 parsing and a small, cited corpus. Create a fixed question set and a baseline before changing chunking, embeddings or retrieval. Then read [advanced RAG patterns](../07-rag/05-advanced-rag-patterns/notes.md) and complete [P03](../12-projects/P03-production-rag/README.md): hybrid retrieval, reranking, ACL filters, tracing and measurable ablations.

**Exit check:** can trace one answer back to authorized source chunks, measure retrieval and answer quality separately, and describe when a vector index is stale or incomplete.

### Stage 3 — Vision and multimodal document understanding

**Read:** [CV fundamentals and tasks](../08-computer-vision/01-image-fundamentals/notes.md), then [OCR, VLMs and multimodal](../08-computer-vision/08-ocr-and-document-vision/notes.md).

**Build:** [P04](../12-projects/P04-vision-service/README.md) first (inference API, preprocessing, batching and error analysis); then [P05](../12-projects/P05-multimodal-doc-rag/README.md) after P03 and P04. Keep a small, legally usable dataset, record a baseline and inspect false positives/negatives rather than reporting only one aggregate score.

**Exit check:** can explain the input/output contract, measure task-appropriate metrics, and decide when OCR, layout parsing, a VLM or text-only extraction is appropriate.

### Stage 4 — Serving, fine-tuning, agents and MCP

**Read:** [LLM serving](../06-genai-llm/03-llm-serving/notes.md), then [fine-tuning](../06-genai-llm/04-fine-tuning/notes.md). Fine-tune only after prompts/RAG/baselines show a concrete gap that training is likely to fix. Read [security and responsible AI](../11-security-governance/04-llm-security/notes.md) before [agents and MCP](../06-genai-llm/05-agents-and-mcp/notes.md).

**Build:** [P06](../12-projects/P06-finetune-and-serve-llm/README.md) after P02; then [P07](../12-projects/P07-agentic-assistant-mcp/README.md) after P03, P06 and the security review. Keep tools allowlisted and independently authorized; never let a model decide tenant permissions or execute arbitrary shell/SQL.

**Exit check:** can justify model choice by measured latency/quality/cost, evaluate a fine-tune against an untouched baseline, and test an agent against malicious/invalid tool arguments.

### Stage 5 — Operations, platform and capstone

**Read in this order:** [CI/CD, IaC and cloud](../10-devops-mlops/03-cicd-iac-and-cloud/notes.md) → [observability and cost](../10-devops-mlops/05-observability-and-cost/notes.md) → [MLOps/LLMOps](../10-devops-mlops/06-mlops-and-llmops/notes.md) → [Kubernetes](../10-devops-mlops/07-kubernetes/notes.md). Revisit [Docker](../10-devops-mlops/02-docker/notes.md) as needed.

**Build:** [P08](../12-projects/P08-kubernetes-deployment/README.md) after P03/P04/P06; [P09](../12-projects/P09-mlops-observability/README.md) after P07/P08; finish with [P10](../12-projects/P10-capstone-document-intelligence/README.md), reusing [AP9](../09-apis-backend/11-integration-capstone/README.md) and the DMP5 parser rather than rebuilding those foundations.

**Exit check:** can deploy, observe, roll back and explain a failure; demonstrate an evaluation, a security boundary and a cost/latency result for the final capstone.

## Repeat this study loop for every chapter

1. **Orient (10–20 min):** read its heading/learning goals and list what you already know. Write 3 questions you need answered.
2. **Read actively:** read one section at a time. Make a short diagram or explain the data/control flow in your own words. Look up primary docs for version-sensitive details.
3. **Build the smallest slice:** implement the central idea before adding framework layers. Start with a deterministic fake/mock; do not begin with paid APIs, GPUs or Kubernetes.
4. **Test and inspect:** run supplied tests, add one normal case, one boundary case and one failure/security case. Read the failure and fix the root cause.
5. **Attempt the worksheet:** answer without looking at solutions. Mark uncertain answers, then compare and correct them.
6. **Complete the mini-project:** add the required tests and a brief result/evaluation table; do not just copy the reference solution.
7. **Teach back:** write a concise explanation of what happens end-to-end, one trade-off, one failure mode and how you measured success.
8. **Checkpoint:** commit the work, record commands/results in a lab log, and check a tracker box only when you can reproduce/explain it unaided.

### A realistic weekly rhythm (flexible)

- **Session 1:** read one chapter and draw its architecture/data flow.
- **Session 2:** implement a minimal baseline and make it run locally.
- **Session 3:** add tests, failure handling and security boundaries.
- **Session 4:** finish a small project extension and measure it.
- **Session 5:** worksheet, teach-back, cleanup and commit. Take more sessions when the concept is new; do not optimize for speed over understanding.

## What to measure and save

For each AI project, save: dataset/source description and license; model/library versions; configuration; baseline; evaluation set and metric definitions; latency (at least p50/p95 when meaningful); cost or resource use; known limitations; and a reproducible run command. Use synthetic data when possible. Keep API keys in environment/secret storage, never in notebooks, logs, prompts or commits.

## When stuck

- Reduce to one input and one expected output; add a small failing test.
- Check the traceback, dependency versions and official docs before changing multiple things.
- For API/model failures, switch to a fake transport or local fixture so learning is not blocked by credentials/quota.
- For GPU/container/cloud-only steps, complete the CPU/local equivalent and record the deployment-specific step as pending.
- Use the prompts in [next-chapter-prompts.md](next-chapter-prompts.md) to ask for the next unfinished chapter only; ask it to inspect the workspace, keep existing completed work intact and verify its tests/links.

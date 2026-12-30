# AI Engineer Roadmap (RAG, GenAI, Vision)

A structured knowledge base and project plan for a Data Scientist moving toward an **AI Engineer** role: building, deploying and operating RAG, GenAI and Computer Vision systems in production.

## How to use this folder

0. Browse [CATALOG.md](CATALOG.md) for a single-file index of every chapter, module, cheatsheet, mini-project, and a master A–Z glossary.
1. Read `00-overview` to see the full picture.
2. **Start from zero** in [01-foundations](01-foundations/README.md): nine modules (terminal, Linux, shell, Git/GitHub, networking, Python, data stack, software engineering, ML/DL/math), each with notes, cheatsheet, worksheet, solutions and a complete mini-project (MP1-MP9).
3. Go through the remaining topic folders `02` to `08` in order (or jump to gaps). Each doc has: what to know, tools, a checklist, and "proof of skill".
4. Build the projects in `09-projects`. They are ordered and interrelated; later projects reuse earlier ones.
5. Follow the [study guide](13-learning-management/README.md) for what to read/build next; use its [copy-ready chapter prompts](13-learning-management/next-chapter-prompts.md) to expand the remaining outlines, and track your own mastery in [progress-tracker.md](13-learning-management/progress-tracker.md).

## Folder map

| Folder | Content |
|---|---|
| [00-overview](00-overview/) | Skill map, roadmap, tool cheat-sheet, role comparison |
| [01-foundations](01-foundations/README.md) | 6 modules: computer systems/OS, networking, Git/shell/tooling, Python, scientific computing, software engineering |
| [02-mathematics-for-ai](02-mathematics-for-ai/README.md) | 10 modules: linear algebra, differential & multivariable calculus, probability, statistical inference, optimization, information theory, numerical computing |
| [03-classical-ml](03-classical-ml/README.md) | 13 modules: ML fundamentals, regression, classification, tree models, clustering, dim reduction, evaluation, feature eng, model selection, statistical learning |
| [04-deep-learning](04-deep-learning/README.md) | 10 modules: NN fundamentals, backprop, optimization/training, CNNs, sequence models, attention, transformers, PyTorch engineering |
| [05-data-engineering](05-data-engineering/README.md) | 10 modules: SQL/databases, NoSQL/caching, formats/lakehouse, pipelines, document processing (DMP5), dataset quality, distributed processing, streaming |
| [06-genai-llm](06-genai-llm/README.md) | 6 modules: LLM fundamentals, APIs/prompting, serving, fine-tuning, agents/MCP, LLM evaluation |
| [07-rag](07-rag/README.md) | 5 modules: information retrieval (BM25/ANN), RAG pipeline, vector DBs, RAG evaluation, advanced RAG |
| [08-computer-vision](08-computer-vision/README.md) | 12 modules: image fundamentals, image processing/geometry, DL vision, detection, segmentation/tracking, dataset eng, eval, OCR, VLMs, video analytics, ONNX/TRT, DeepStream |
| [09-apis-backend](09-apis-backend/README.md) | 11 modules: HTTP/REST, FastAPI, software architecture, async, streaming, auth, DB, jobs, distributed systems, reliability, ingestion capstone (AP9) |
| [10-devops-mlops](10-devops-mlops/README.md) | 10 modules: Linux ops, Docker, CI/CD/IaC/Cloud, cloud networking/IAM, observability/cost, MLOps/LLMOps, Kubernetes, GPU computing |
| [11-security-governance](11-security-governance/README.md) | 6 modules: AppSec, AuthN/Z, InfraSec, LLM security, data privacy/governance, model supply chain |
| [12-projects](12-projects/README.md) | Foundation mini-projects (`00-mini-projects/`) + 11 three-stage portfolio specifications (`P01`–`P11`) |
| [13-learning-management](13-learning-management/README.md) | Mastery matrix (0–5), study schedule, assessment strategy, learning plan, progress tracker, interview prep |
| [14-reference](14-reference/README.md) | Master glossary, formula reference, commands, architecture patterns, reading list, research papers |
| [15-speech-and-audio-ai](15-speech-and-audio-ai/README.md) | 6 modules + offline voice assistant mini-project: audio, DSP/FFT, ASR, TTS, VAD, voice agents |
| [16-robotics-and-edge-ai](16-robotics-and-edge-ai/README.md) | *(Optional Specialization)* 5 modules + robot sim mini-project: kinematics, ROS 2, SLAM, planning, industrial control |
| [17-specializations](17-specializations/README.md) | *(Optional Specializations)* 4 modules: Reinforcement Learning, Causal Inference, Graph ML, Recommender Systems |

## Big picture

```mermaid
flowchart LR
    A[Foundations<br/>Terminal, Linux, Git, Python, ML] --> B[Data<br/>SQL, pipelines, parsing, quality]
    A --> C[APIs & Backend<br/>FastAPI, async, auth]
    B --> D[RAG]
    A --> E[GenAI / LLMs]
    A --> F[Vision]
    E --> D
    F --> G[Multimodal]
    D --> G
    C --> H[Docker]
    D --> H
    E --> H
    F --> H
    H --> I[Kubernetes]
    I --> J[MLOps & Observability]
    J --> K[Production AI System]
    L[Security & Governance] --> K
    G --> K
```

## Priority legend used across docs

- **[Must]** - expected in almost every AI engineer job
- **[Should]** - frequently asked / differentiating
- **[Nice]** - specialization or bonus

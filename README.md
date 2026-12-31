# AI Engineer Roadmap (Playful & MIT-Rigorous)

A structured, project-driven knowledge base for mastering AI—from Python and Mathematics for AI through Classical ML, Deep Learning, GenAI/LLMs, RAG, Computer Vision, and production MLOps.

> **Start with the review & upgrade plan:** see [_professor-review/README.md](_professor-review/README.md) for the honest audit, the **Quest Lesson Format** ([05-playful-lesson-template-and-sample.md](_professor-review/05-playful-lesson-template-and-sample.md)), and the phased roadmap ([03-next-plan.md](_professor-review/03-next-plan.md)).

## How to use this folder

0. Browse [CATALOG.md](CATALOG.md) for a single-file index of every chapter, module, and project.
1. Read [00-overview/roadmap.md](00-overview/roadmap.md) to see the full 18-chapter path.
2. **Start from zero** in [01-foundations](01-foundations/README.md) (6 modules: OS/systems, networking, Git/shell, Python, scientific computing, software engineering).
3. Build your **AI core** in order: [02-mathematics-for-ai](02-mathematics-for-ai/README.md) → [03-classical-ml](03-classical-ml/README.md) → [04-deep-learning](04-deep-learning/README.md).
4. Layer on **Data, GenAI, RAG, Vision, APIs, DevOps & Security** (`05` through `11`).
5. Build the projects in [12-projects](12-projects/README.md) (`00-mini-projects/` + `P01`–`P11`).
6. Track mastery, XP, and daily progress in [13-learning-management](13-learning-management/README.md) (`make progress`).

## Quick commands

```bash
make setup     # Create .venv and install requirements/core.txt
make test      # Run all module test suites
make check     # Verify CATALOG.md and navigation links
make progress  # Show current XP, level, and completed lessons
make web       # Build web/dist/ (manifest, lazy modules, cards, assets)
make serve-web # Build and serve Public Wiki locally on :8080
```

## Interactive Web Portal (Public Wiki & Personal Studio)

This curriculum includes an interactive React/KaTeX/Mermaid learning portal (`web/`) that runs in two modes—see **[PORTAL_GUIDE.md](PORTAL_GUIDE.md)** for full setup and feature details:

- **Public Wiki Mode (`make serve-web`):** Static site for Cloudflare/GitHub Pages with ephemeral in-browser Python (`Pyodide`), SM-2 flashcards, and `localStorage` XP.
- **Personal Studio Mode (`docker compose -f personal/docker-compose.yml up --build`):** Local FastAPI + SQLite edition (`http://127.0.0.1:8000`) with real Python/PyTorch execution, `matplotlib` plot output, saved run history, SM-2 persistence, and a weekly Markdown journal.

## Folder map

| Folder | Content |
|---|---|
| [00-overview](00-overview/roadmap.md) | Skill map, roadmap, tool cheat-sheet, role comparison |
| [01-foundations](01-foundations/README.md) | 6 modules: computer systems/OS, networking, Git/shell/tooling, Python, scientific computing, software engineering |
| [02-mathematics-for-ai](02-mathematics-for-ai/README.md) | 8 modules: linear algebra, differential & multivariable calculus, probability, statistical inference, optimization, information theory, numerical computing |
| [03-classical-ml](03-classical-ml/README.md) | 13 modules (`01`–`13`) + 3 mini-projects: ML fundamentals, regression, classification, trees, clustering, dim reduction, evaluation, feature eng, model selection, statistical learning, time series, XAI, calibration |
| [04-deep-learning](04-deep-learning/README.md) | 10 modules (`01`–`10`): NN fundamentals, backprop, optimization/training, CNNs, sequence models, attention, transformers, PyTorch engineering, distributed training, model compression |
| [05-data-engineering](05-data-engineering/README.md) | 8 modules (`01`–`08`) + 1 mini-project: SQL/databases, NoSQL/caching, formats/lakehouse, pipelines, document processing, dataset quality, distributed processing, streaming |
| [06-genai-llm](06-genai-llm/README.md) | 6 modules (`01`–`06`): LLM fundamentals, APIs/prompting, serving, fine-tuning, agents/MCP, LLM evaluation |
| [07-rag](07-rag/README.md) | 5 modules (`01`–`05`): information retrieval (BM25/ANN), RAG pipeline, vector DBs, RAG evaluation, advanced RAG |
| [08-computer-vision](08-computer-vision/README.md) | 12 modules (`01`–`12`) + Busbar Counter capstone (`13`, Arcade A10): image fundamentals, processing, DL vision, detection, segmentation/tracking, dataset eng, eval, OCR, VLMs, video, ONNX/TRT, DeepStream |
| [09-apis-backend](09-apis-backend/README.md) | 11 modules (`01`–`11`): HTTP/REST, FastAPI, software architecture, async, streaming, auth, DB, jobs, distributed systems, reliability, ingestion capstone |
| [10-devops-mlops](10-devops-mlops/README.md) | 8 modules (`01`–`08`): Linux ops, Docker, CI/CD/IaC/Cloud, cloud networking/IAM, observability/cost, MLOps/LLMOps, Kubernetes, GPU computing |
| [11-security-governance](11-security-governance/README.md) | 7 modules (`01`–`07`): AppSec, AuthN/Z, InfraSec, LLM security, data privacy/governance, model supply chain, responsible AI & fairness |
| [12-projects](12-projects/README.md) | Foundation mini-projects (`00-mini-projects/`) + 11 three-stage portfolio specifications (`P01`–`P11`) |
| [13-learning-management](13-learning-management/README.md) | Mastery matrix, study schedule, assessment strategy, learning plan, progress tracker, `progress.yaml`, interview prep |
| [14-reference](14-reference/README.md) | Master glossary, formula reference, commands, architecture patterns, reading list, research papers |
| [15-speech-and-audio-ai](15-speech-and-audio-ai/README.md) | 6 modules (`01`–`06`) + offline voice assistant mini-project: audio, DSP/FFT, ASR, TTS, VAD, voice agents |
| [16-robotics-and-edge-ai](16-robotics-and-edge-ai/README.md) | *(Optional Specialization)* 5 modules (`01`–`05`) + robot sim mini-project: kinematics, ROS 2, SLAM, planning, industrial control |
| [17-specializations](17-specializations/README.md) | *(Optional Specializations)* 4 modules (`01`–`04`): Reinforcement Learning (6 Quest lessons + A7), Causal Inference, Graph ML, Recommender Systems |
| [18-nlp](18-nlp/README.md) | 6 Quest lessons (`01`–`06`): tokenization/BPE, word embeddings, contextual search (A9), sequence labeling, MT, evaluation |
| [19-generative-models](19-generative-models/README.md) | 5 Quest lessons (`01`–`05`): GMMs, autoencoders, VAEs (A6), GANs, diffusion models |
| [20-ai-strategy-and-system-design](20-ai-strategy-and-system-design/README.md) | 7 lessons (`01`–`07`): choosing AI projects, product anatomy, responsible AI, AI & work, ML system design, A/B testing, research frontiers |

## Big picture

```mermaid
flowchart LR
    A[01 Foundations] --> M[02 Math for AI]
    M --> ML[03 Classical ML]
    ML --> DL[04 Deep Learning]
    A --> B[05 Data Engineering]
    A --> C[09 APIs & Backend]
    DL --> E[06 GenAI / LLMs]
    DL --> F[08 Vision]
    B --> D[07 RAG]
    E --> D
    E --> G[Multimodal]
    F --> G
    D --> G
    C --> H[10 DevOps & MLOps]
    G --> H
    L[11 Security & Governance] --> K[Production AI System]
    H --> K
```

## Priority legend used across docs

- **[Must]** - expected in almost every AI engineer job
- **[Should]** - frequently asked / differentiating
- **[Nice]** - specialization or bonus

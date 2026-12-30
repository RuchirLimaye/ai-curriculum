# Complete Prerequisite Graph (All 88 Curriculum Modules)

Every module in tracks `01`–`11` (88 modules total) is listed below with its direct prerequisites. Foundational subjects strictly precede advanced topics (e.g., Jacobians before VJPs, Probability before Concentration Inequalities, Information Retrieval before Advanced RAG, Attention before Transformers, GPU Architecture before Roofline Analysis, Linear Algebra before SVD/PCA, Statistics before Model Calibration).

```mermaid
flowchart TD
    T01[01 Foundations: 01-06] --> T02[02 Math for AI: 01-08]
    T02 --> T03[03 Classical ML: 01-10]
    T02 --> T04[04 Deep Learning: 01-08]
    T01 --> T05[05 Data Engineering: 01-08]
    T01 --> T09[09 APIs & Backend: 01-11]
    T04 --> T06[06 GenAI & LLMs: 01-06]
    T05 --> T07[07 RAG: 01-05]
    T06 --> T07
    T04 --> T08[08 Computer Vision: 01-12]
    T09 --> T10[10 DevOps, MLOps & GPU: 01-08]
    T06 --> T10
    T09 --> T11[11 Security & Governance: 01-06]
    T10 --> T11
```

| # | Module | Direct Prerequisites |
|---|---|---|
| 1 | `01-foundations/01-computer-systems-and-os` | None (Entry point) |
| 2 | `01-foundations/02-networking-fundamentals` | 01-foundations/01 |
| 3 | `01-foundations/03-git-shell-and-tooling` | 01-foundations/01 |
| 4 | `01-foundations/04-python-programming` | 01-foundations/03 |
| 5 | `01-foundations/05-python-scientific-computing` | 01-foundations/04 |
| 6 | `01-foundations/06-software-engineering` | 01-foundations/02, 01-foundations/04 |
| 7 | `02-mathematics-for-ai/01-linear-algebra` | 01-foundations/04 |
| 8 | `02-mathematics-for-ai/02-differential-calculus` | 02-mathematics-for-ai/01 |
| 9 | `02-mathematics-for-ai/03-multivariable-calculus` | 02-mathematics-for-ai/01, 02-mathematics-for-ai/02 |
| 10 | `02-mathematics-for-ai/04-probability-theory` | 01-foundations/04 |
| 11 | `02-mathematics-for-ai/05-statistical-inference` | 02-mathematics-for-ai/04 |
| 12 | `02-mathematics-for-ai/06-optimization` | 02-mathematics-for-ai/03, 02-mathematics-for-ai/05 |
| 13 | `02-mathematics-for-ai/07-information-theory` | 02-mathematics-for-ai/04 |
| 14 | `02-mathematics-for-ai/08-numerical-computing` | 02-mathematics-for-ai/01, 02-mathematics-for-ai/02 |
| 15 | `03-classical-ml/01-ml-fundamentals` | 01-foundations/05, 02-mathematics-for-ai/04 |
| 16 | `03-classical-ml/02-regression` | 03-classical-ml/01, 02-mathematics-for-ai/01, 02-mathematics-for-ai/06 |
| 17 | `03-classical-ml/03-classification` | 03-classical-ml/02, 02-mathematics-for-ai/07 |
| 18 | `03-classical-ml/04-tree-based-models` | 03-classical-ml/03, 02-mathematics-for-ai/07 |
| 19 | `03-classical-ml/05-clustering` | 03-classical-ml/01, 02-mathematics-for-ai/01 |
| 20 | `03-classical-ml/06-dimensionality-reduction` | 02-mathematics-for-ai/01 (SVD/Eigen), 03-classical-ml/05 |
| 21 | `03-classical-ml/07-model-evaluation` | 02-mathematics-for-ai/05 (Statistics), 03-classical-ml/03 |
| 22 | `03-classical-ml/08-feature-engineering` | 03-classical-ml/01, 01-foundations/05 |
| 23 | `03-classical-ml/09-model-selection` | 03-classical-ml/07, 03-classical-ml/08 |
| 24 | `03-classical-ml/10-statistical-learning` | 02-mathematics-for-ai/04, 02-mathematics-for-ai/05, 03-classical-ml/09 |
| 25 | `04-deep-learning/01-neural-network-fundamentals` | 02-mathematics-for-ai/01, 03-classical-ml/03 |
| 26 | `04-deep-learning/02-backpropagation` | 02-mathematics-for-ai/03 (Jacobians), 04-deep-learning/01 |
| 27 | `04-deep-learning/03-optimization-and-training` | 02-mathematics-for-ai/06, 02-mathematics-for-ai/08, 04-deep-learning/02 |
| 28 | `04-deep-learning/04-cnn-architectures` | 04-deep-learning/02, 04-deep-learning/03 |
| 29 | `04-deep-learning/05-sequence-models` | 04-deep-learning/02, 04-deep-learning/03 |
| 30 | `04-deep-learning/06-attention-mechanisms` | 04-deep-learning/05, 02-mathematics-for-ai/08 |
| 31 | `04-deep-learning/07-transformers` | 04-deep-learning/06 (Attention) |
| 32 | `04-deep-learning/08-pytorch-engineering` | 04-deep-learning/03, 04-deep-learning/07 |
| 33 | `05-data-engineering/01-sql-and-databases` | 01-foundations/04 |
| 34 | `05-data-engineering/02-nosql-and-caching` | 05-data-engineering/01 |
| 35 | `05-data-engineering/03-data-formats-and-storage` | 05-data-engineering/01 |
| 36 | `05-data-engineering/04-data-pipelines` | 05-data-engineering/03, 01-foundations/06 |
| 37 | `05-data-engineering/05-document-processing` | 05-data-engineering/01, 05-data-engineering/04 |
| 38 | `05-data-engineering/06-datasets-and-quality` | 05-data-engineering/05, 03-classical-ml/09 |
| 39 | `05-data-engineering/07-distributed-data-processing` | 05-data-engineering/03, 05-data-engineering/04 |
| 40 | `05-data-engineering/08-streaming-systems` | 05-data-engineering/04, 01-foundations/02 |
| 41 | `06-genai-llm/01-llm-fundamentals` | 04-deep-learning/07 (Transformers), 02-mathematics-for-ai/07 |
| 42 | `06-genai-llm/02-llm-apis-and-prompting` | 06-genai-llm/01, 01-foundations/02 |
| 43 | `06-genai-llm/03-llm-serving` | 06-genai-llm/01, 06-genai-llm/02 |
| 44 | `06-genai-llm/04-fine-tuning` | 06-genai-llm/01, 04-deep-learning/08 |
| 45 | `06-genai-llm/05-agents-and-mcp` | 06-genai-llm/02, 11-security-governance/01 |
| 46 | `06-genai-llm/06-llm-evaluation` | 06-genai-llm/02, 02-mathematics-for-ai/05 |
| 47 | `07-rag/01-information-retrieval` | 05-data-engineering/05, 02-mathematics-for-ai/01 |
| 48 | `07-rag/02-rag-pipeline` | 07-rag/01 (IR), 06-genai-llm/02 |
| 49 | `07-rag/03-vector-databases` | 07-rag/01 (IR), 05-data-engineering/01 |
| 50 | `07-rag/04-rag-evaluation` | 07-rag/02, 06-genai-llm/06 |
| 51 | `07-rag/05-advanced-rag-patterns` | 07-rag/01, 07-rag/02, 07-rag/03, 07-rag/04 |
| 52 | `08-computer-vision/01-image-fundamentals` | 01-foundations/05 |
| 53 | `08-computer-vision/02-image-processing` | 08-computer-vision/01, 02-mathematics-for-ai/01 |
| 54 | `08-computer-vision/03-deep-learning-for-vision` | 08-computer-vision/01, 04-deep-learning/04 |
| 55 | `08-computer-vision/04-object-detection` | 08-computer-vision/03 |
| 56 | `08-computer-vision/05-segmentation-and-tracking` | 08-computer-vision/04, 02-mathematics-for-ai/04 |
| 57 | `08-computer-vision/06-dataset-engineering` | 08-computer-vision/01, 03-classical-ml/09 |
| 58 | `08-computer-vision/07-vision-evaluation` | 08-computer-vision/04, 03-classical-ml/07 |
| 59 | `08-computer-vision/08-ocr-and-document-vision` | 08-computer-vision/01, 05-data-engineering/05 |
| 60 | `08-computer-vision/09-vision-language-models` | 08-computer-vision/03, 06-genai-llm/01 |
| 61 | `08-computer-vision/10-video-analytics` | 08-computer-vision/05 |
| 62 | `08-computer-vision/11-model-optimization` | 08-computer-vision/04, 04-deep-learning/08 |
| 63 | `08-computer-vision/12-edge-ai-and-deepstream` | 08-computer-vision/10, 08-computer-vision/11, 10-devops-mlops/08 |
| 64 | `09-apis-backend/01-http-and-rest` | 01-foundations/02 |
| 65 | `09-apis-backend/02-fastapi` | 09-apis-backend/01, 01-foundations/06 |
| 66 | `09-apis-backend/03-software-architecture` | 09-apis-backend/02 |
| 67 | `09-apis-backend/04-async-and-concurrency` | 09-apis-backend/02 |
| 68 | `09-apis-backend/05-streaming-and-files` | 09-apis-backend/04 |
| 69 | `09-apis-backend/06-authentication-and-authorization` | 09-apis-backend/02 |
| 70 | `09-apis-backend/07-database-and-migrations` | 09-apis-backend/02, 05-data-engineering/01 |
| 71 | `09-apis-backend/08-background-jobs-and-messaging` | 09-apis-backend/04, 05-data-engineering/02 |
| 72 | `09-apis-backend/09-distributed-systems` | 09-apis-backend/08, 05-data-engineering/08 |
| 73 | `09-apis-backend/10-reliability-and-testing` | 09-apis-backend/05, 09-apis-backend/06, 09-apis-backend/07, 09-apis-backend/09 |
| 74 | `09-apis-backend/11-integration-capstone` | 09-apis-backend/01..10, 05-data-engineering/05 |
| 75 | `10-devops-mlops/01-linux-operations` | 01-foundations/01 |
| 76 | `10-devops-mlops/02-docker` | 10-devops-mlops/01, 09-apis-backend/02 |
| 77 | `10-devops-mlops/03-cicd-iac-and-cloud` | 10-devops-mlops/02, 01-foundations/03 |
| 78 | `10-devops-mlops/04-cloud-networking-and-iam` | 10-devops-mlops/03, 01-foundations/02 |
| 79 | `10-devops-mlops/05-observability-and-cost` | 10-devops-mlops/02, 09-apis-backend/10 |
| 80 | `10-devops-mlops/06-mlops-and-llmops` | 10-devops-mlops/05, 06-genai-llm/06 |
| 81 | `10-devops-mlops/07-kubernetes` | 10-devops-mlops/02, 10-devops-mlops/04 |
| 82 | `10-devops-mlops/08-gpu-computing-infrastructure` | 10-devops-mlops/01, 04-deep-learning/08 |
| 83 | `11-security-governance/01-application-security` | 09-apis-backend/01 |
| 84 | `11-security-governance/02-authentication-and-authorization` | 09-apis-backend/06 |
| 85 | `11-security-governance/03-infrastructure-security` | 10-devops-mlops/02, 10-devops-mlops/04 |
| 86 | `11-security-governance/04-llm-security` | 11-security-governance/01, 06-genai-llm/02, 07-rag/02 |
| 87 | `11-security-governance/05-data-privacy-and-governance` | 05-data-engineering/05, 11-security-governance/01 |
| 88 | `11-security-governance/06-model-supply-chain-security` | 10-devops-mlops/06, 11-security-governance/03 |
| 89 | `03-classical-ml/11-time-series-and-forecasting` | `03-classical-ml/02`, `03-classical-ml/09` |
| 90 | `03-classical-ml/12-explainable-ai` | `03-classical-ml/03`, `03-classical-ml/04` |
| 91 | `03-classical-ml/13-calibration-and-uncertainty` | `03-classical-ml/07`, `02-mathematics-for-ai/05` |
| 92 | `04-deep-learning/09-distributed-training` | `04-deep-learning/08`, `10-devops-mlops/08` |
| 93 | `04-deep-learning/10-model-compression` | `04-deep-learning/08` |
| 94 | `15-speech-and-audio-ai/01-audio-fundamentals` | `02-mathematics-for-ai/08` |
| 95 | `15-speech-and-audio-ai/02-dsp-and-spectral-features` | `15-speech-and-audio-ai/01`, `02-mathematics-for-ai/01` |
| 96 | `15-speech-and-audio-ai/03-automatic-speech-recognition` | `15-speech-and-audio-ai/02`, `04-deep-learning/07` |
| 97 | `15-speech-and-audio-ai/04-text-to-speech` | `15-speech-and-audio-ai/02` |
| 98 | `15-speech-and-audio-ai/05-vad-and-speaker-processing` | `15-speech-and-audio-ai/02` |
| 99 | `15-speech-and-audio-ai/06-real-time-audio-and-voice-agents` | `15-speech-and-audio-ai/03`, `04`, `05`, `06-genai-llm/02` |
| 100 | `16-robotics-and-edge-ai/01-robotics-fundamentals` *(Opt. Spec.)* | `02-mathematics-for-ai/01` |
| 101 | `16-robotics-and-edge-ai/02-ros2-architecture` *(Opt. Spec.)* | `16-robotics-and-edge-ai/01` |
| 102 | `16-robotics-and-edge-ai/03-robot-perception-and-slam` *(Opt. Spec.)* | `16-robotics-and-edge-ai/01`, `08-computer-vision/02` |
| 103 | `16-robotics-and-edge-ai/04-motion-planning-and-simulation` *(Opt. Spec.)* | `16-robotics-and-edge-ai/03` |
| 104 | `16-robotics-and-edge-ai/05-real-time-control-and-industrial` *(Opt. Spec.)* | `16-robotics-and-edge-ai/02`, `08-computer-vision/12` |
| 105 | `17-specializations/01-reinforcement-learning` *(Opt. Spec.)* | `02-mathematics-for-ai/04`, `04-deep-learning/03` |
| 106 | `17-specializations/02-causal-inference` *(Opt. Spec.)* | `02-mathematics-for-ai/05` |
| 107 | `17-specializations/03-graph-machine-learning` *(Opt. Spec.)* | `02-mathematics-for-ai/01`, `04-deep-learning/01` |
| 108 | `17-specializations/04-recommender-systems` *(Opt. Spec.)* | `07-rag/01`, `02-mathematics-for-ai/01` |

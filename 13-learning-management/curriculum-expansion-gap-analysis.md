# Curriculum Expansion Gap Analysis (Phase 1)

**Audit Date:** 2026-12-29  
**Baseline:** 88 curriculum modules across tracks `01`–`11`, `00-overview`, `12-projects` (`P01`–`P11`), `13-learning-management`, `14-reference`, and `requirements/`.

---

## Classification Legend
- **ADEQUATELY COVERED** — Existing content is sufficient.
- **PARTIALLY COVERED** — Content exists but needs targeted expansion in place.
- **MISSING** — Requires new module(s) or a new dedicated track.
- **SPECIALIZATION** — Valuable advanced material; placed in an optional specialization track/module so the core path stays focused.
- **DUPLICATE** — Already covered elsewhere; do not create redundant modules.

---

## Phase 2 Topics — Core Curriculum Expansion

| Proposed Topic | Classification | Existing Module Path(s) | Action / Target Location |
|---|---|---|---|
| **A. Speech and Audio AI** (Audio fundamentals, DSP/FFT/STFT/Mel/MFCC, ASR/CTC/Whisper, Neural TTS/Vocoders, VAD, Speaker Diarization, Real-time streaming, Voice agents) | **MISSING** | None (only text/vision covered in `06-genai-llm`, `08-computer-vision`) | Create dedicated track **`15-speech-and-audio-ai/`** (6 modules `01`–`06` + standardized offline voice assistant mini-project), preserving `00`–`14` numbering. |
| **B. Time-Series Analysis & Forecasting** (Trend/seasonality, stationarity, ACF/PACF, AR/MA/ARMA/ARIMA/SARIMA, exponential smoothing, ML/LSTM/Transformer forecasting, anomaly detection, drift, MAPE limits) | **MISSING** | None (`04-deep-learning/05-sequence-models` covers general RNN/LSTM only) | Add **`03-classical-ml/11-time-series-and-forecasting/`** + standardized sensor forecasting & anomaly-detection mini-project. |
| **C. Explainable AI & Interpretability** (Feature/permutation importance, SHAP, LIME, PDP, ICE, counterfactuals, saliency maps, Grad-CAM, error attribution) | **PARTIALLY COVERED** | `08-computer-vision/01-image-fundamentals/notes.md` (mentions Grad-CAM briefly); `03-classical-ml/` lacks XAI | Add **`03-classical-ml/12-explainable-ai/`** (tabular + CV attribution) + standardized explanation dashboard mini-project. |
| **D. Model Calibration & Uncertainty** (Reliability diagrams, Platt scaling, Isotonic, ECE, Brier score, aleatoric/epistemic, MC dropout, BNNs, conformal prediction, selective abstention) | **PARTIALLY COVERED** | `03-classical-ml/07-model-evaluation/` (covers Brier score only); `07-rag/02-rag-pipeline` (IDK guard) | Add **`03-classical-ml/13-calibration-and-uncertainty/`** + standardized selective-abstention mini-project. |
| **E. Data-Centric AI & Active Learning** (Data/label quality, label noise, IAA disagreement, augmentation, synthetic data, class imbalance, active learning, uncertainty sampling, HITL, lineage, leakage) | **PARTIALLY COVERED** | `05-data-engineering/06-datasets-and-quality/` (202 lines: validation, dedup, splits, cards); `08-computer-vision/06-dataset-engineering/` (class weights, leakage, augmentation) | Expand **`05-data-engineering/06-datasets-and-quality/`** and **`08-computer-vision/06-dataset-engineering/`** with active learning (entropy/margin sampling), label-noise detection, Fleiss/Cohen IAA, and HITL loop; add standardized active-learning mini-project. |

---

## Phase 3 Topics — Advanced AI Specializations

| Proposed Topic | Classification | Existing Module Path(s) | Action / Target Location |
|---|---|---|---|
| **A. Reinforcement Learning** (MDPs, Bellman, DP, MC, TD, Q-learning, DQN, Policy Gradients, Actor-Critic, PPO, reward design) | **SPECIALIZATION** | None (only RLHF mentioned in `06-genai-llm/04-fine-tuning`) | Add **`17-specializations/01-reinforcement-learning/`** (optional specialization). |
| **B. Causal Inference** (Causal DAGs, confounding, interventions, backdoor/frontdoor, propensity scores, CATE/ATE, counterfactuals) | **SPECIALIZATION** | None | Add **`17-specializations/02-causal-inference/`** (optional specialization). |
| **C. Graph Machine Learning** (Graph theory, embeddings, GCN, GraphSAGE, GAT, link prediction, node classification, sampling) | **SPECIALIZATION** | None (`07-rag/05-advanced-rag-patterns` only touches GraphRAG) | Add **`17-specializations/03-graph-machine-learning/`** (optional specialization). |
| **D. Recommender Systems** (CF, content-based, matrix factorization, two-tower, candidate retrieval, ranking, LTR, NDCG, cold-start) | **SPECIALIZATION** | `07-rag/01-information-retrieval/` covers ranking metrics (`MRR`, `nDCG@k`) | Add **`17-specializations/04-recommender-systems/`** (cross-links `07-rag/01` for ranking metrics). |
| **E. Distributed Model Training** (DDP, Model/Pipeline/Tensor parallelism, AllReduce/Ring, FSDP, ZeRO-1/2/3, bottlenecks) | **MISSING** (Core Advanced DL) | `04-deep-learning/08-pytorch-engineering/` (single-node/grad-accum only) | Add **`04-deep-learning/09-distributed-training/`**. |
| **F. Model Compression & Optimization** (PTQ, QAT, pruning, knowledge distillation, sparsity, low-rank decomposition, mixed precision) | **PARTIALLY COVERED** | `08-computer-vision/11-model-optimization/` (ONNX/TRT/INT8 PTQ); `06-genai-llm/03-llm-serving/` (AWQ/GPTQ/FP8) | Add **`04-deep-learning/10-model-compression/`** covering general pruning, QAT, knowledge distillation, sparsity, and low-rank decomposition (cross-linking `08-cv/11` and `06-genai-llm/03` without duplication). |

---

## Phase 4 Topics — Robotics and Edge AI Specialization

| Proposed Topic | Classification | Existing Module Path(s) | Action / Target Location |
|---|---|---|---|
| **Robotics & Edge AI** (Kinematics/dynamics/frames, ROS 2, RGB-D/LiDAR/sensor fusion, Odometry/SLAM, Motion planning/MoveIt 2, Real-time deterministic loops, Gazebo/Isaac Sim/sim2real, Imitation/VLA, PLC/OPC-UA/Modbus/MQTT) | **MISSING** (Specialization) | `08-computer-vision/12-edge-ai-and-deepstream/` covers Jetson/TensorRT/DeepStream/thermal throttling only | Create **`16-robotics-and-edge-ai/`** (5 modules `01`–`05` + simulated perception-and-control mini-project), cross-referencing `08-cv/12` for Jetson/DeepStream so zero Edge-AI content is duplicated. |

---

## Phase 5 Topics — Advanced LLM Engineering

| Proposed Topic | Classification | Existing Module Path(s) | Action / Target Location |
|---|---|---|---|
| **RoPE, RMSNorm, GQA, MoE** | **PARTIALLY COVERED** | `04-deep-learning/07-transformers/` (mentions RoPE, sinusoidal PE, block params); `04-dl/03` (implements RMSNorm) | Expand **`04-deep-learning/07-transformers/`** with RoPE rotation, GQA KV-head savings, and MoE top-k routing code + tests. |
| **KV cache internals, Continuous batching, PagedAttention, Speculative decoding** | **ADEQUATELY COVERED** (with lab depth upgrade) | `06-genai-llm/03-llm-serving/` (112 lines + `solutions_code.py` + 6 unit tests) | Retain & cross-link; add KV-cache bytes formula & roofline link. |
| **Context compression & Long-context strategies** | **PARTIALLY COVERED** | `06-genai-llm/02-llm-apis-and-prompting/` (budget trimming); `07-rag/05` (parent-child) | Expand **`06-genai-llm/01-llm-fundamentals/`** / **`07-rag/05-advanced-rag-patterns/`** with long-context attention scaling & context compression. |
| **Agent planning loops, Tool failure handling, Multi-agent coordination** | **PARTIALLY COVERED** | `06-genai-llm/05-agents-and-mcp/` (110 lines + 7 tests) | Expand **`06-genai-llm/05-agents-and-mcp/`** with multi-agent handoff/supervisor coordination & retry/circuit-breaker tool recovery. |
| **Multimodal VLM eval, Grounding/hallucination, Tracing, Cost/latency, Judge calibration** | **PARTIALLY COVERED** | `06-genai-llm/06-llm-evaluation/`, `07-rag/04-rag-evaluation/`, `08-computer-vision/09-vision-language-models/`, `10-devops-mlops/05-observability-and-cost/` | Expand **`06-genai-llm/06-llm-evaluation/`** with grounding/hallucination rate, VLM eval metrics, and judge calibration experiments. |

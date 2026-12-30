# Curriculum Expansion Report

**Date:** 2026-12-29  
**Workspace:** `/home/ruchir/Desktop/Practice`

## 1. Existing Modules Retained (88 Baseline Modules)
All 88 existing modules across `01-foundations` (6), `02-mathematics-for-ai` (8), `03-classical-ml` (10), `04-deep-learning` (8), `05-data-engineering` (8), `06-genai-llm` (6), `07-rag` (5), `08-computer-vision` (12), `09-apis-backend` (11), `10-devops-mlops` (8), and `11-security-governance` (6) were retained without deletion.

## 2. Existing Modules Improved
- `04-deep-learning/07-transformers`: Added RoPE rotation, GQA KV-cache compression ratio, and MoE top-k routing implementations + tests.
- `05-data-engineering/06-datasets-and-quality` & `08-computer-vision/06-dataset-engineering`: Expanded with Data-Centric AI, IAA, label noise, and active-learning entropy sampling + tests.
- `06-genai-llm/05-agents-and-mcp`: Expanded with multi-agent coordination and transient vs permanent tool failure recovery.
- `06-genai-llm/06-llm-evaluation`: Added `faithfulness_rate` and `hallucination_rate` metrics + tests.
- `07-rag/05-advanced-rag-patterns`: Added context compression & long-context assembly strategies.

## 3. New Modules Created (+20 Modules -> 108 Total)
- **Core Classical ML (`03-classical-ml`):**
  - `11-time-series-and-forecasting`
  - `12-explainable-ai`
  - `13-calibration-and-uncertainty`
- **Core Advanced Deep Learning (`04-deep-learning`):**
  - `09-distributed-training` (DDP, TP, PP, FSDP, ZeRO-1/2/3)
  - `10-model-compression` (PTQ, QAT, pruning, knowledge distillation)
- **Speech & Audio AI (`15-speech-and-audio-ai` — 6 modules):**
  - `01-audio-fundamentals`, `02-dsp-and-spectral-features`, `03-automatic-speech-recognition`, `04-text-to-speech`, `05-vad-and-speaker-processing`, `06-real-time-audio-and-voice-agents`
- **Robotics & Edge AI (`16-robotics-and-edge-ai` — 5 Optional Specialization modules):**
  - `01-robotics-fundamentals`, `02-ros2-architecture`, `03-robot-perception-and-slam`, `04-motion-planning-and-simulation`, `05-real-time-control-and-industrial`
- **Advanced AI Specializations (`17-specializations` — 4 Optional Specialization modules):**
  - `01-reinforcement-learning`, `02-causal-inference`, `03-graph-machine-learning`, `04-recommender-systems`

## 4. Topics Deliberately Not Added as Separate Modules (and Why)
- **Separate Data-Centric AI module:** Avoided duplicating `05-data-engineering/06-datasets-and-quality` and `08-computer-vision/06-dataset-engineering`; expanded both in place instead.
- **Separate Jetson/TensorRT module in `16-robotics-and-edge-ai`:** Cross-referenced `08-computer-vision/12-edge-ai-and-deepstream` rather than duplicating Edge AI material.
- **Separate KV-cache / PagedAttention module:** Already covered in `06-genai-llm/03-llm-serving`.

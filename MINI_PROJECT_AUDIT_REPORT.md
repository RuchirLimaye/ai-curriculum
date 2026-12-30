# Mini-Project Audit Report

**Date:** 2026-12-29

## 1. Existing Mini-Projects Retained
- **Foundations (`MP1`–`MP9`):** Retained in `01-foundations/*/mini-project/`, `10-devops-mlops/01-linux-operations/mini-project/`, and `12-projects/00-mini-projects/MP9-ml-dl-math-legacy/`.
- **Data Engineering (`DMP1`–`DMP6`):** Retained in `05-data-engineering/*/mini-project/`.
- **APIs & Backend (`AP1`–`AP9`):** Retained in `09-apis-backend/*/mini-project/` and `11-integration-capstone/`.
- **Module Labs:** Retained across `06-genai-llm`, `07-rag`, `08-computer-vision`, `10-devops-mlops`, and `11-security-governance`.

## 2. New Standardized Mini-Projects Created (6)
Each follows the 15-item standard layout (`README.md`, `problem-statement.md`, `prerequisites.md`, `requirements.md`, `architecture.md`, `implementation/` starter stubs, `tests/`, `datasets/`, `experiments/`, `evaluation.md`, `expected-deliverables.md`, `extension-challenges.md`, separate `solution/`, `references.md`):
1. `15-speech-and-audio-ai/mini-project-offline-voice-assistant/`
2. `03-classical-ml/mini-project-timeseries-anomaly/`
3. `03-classical-ml/mini-project-xai-dashboard/`
4. `03-classical-ml/mini-project-selective-abstention/`
5. `05-data-engineering/mini-project-active-learning/`
6. `16-robotics-and-edge-ai/mini-project-robot-sim/`

## 3. Separation of Starter Code vs. Solutions
All 6 new mini-projects place starter `NotImplementedError` stubs in `implementation/` and complete reference implementations in a separate `solution/` directory, preventing learners from seeing ready-to-run answers before attempting the problem. All 6 `solution/` suites pass `unittest discover -s tests`.

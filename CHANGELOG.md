# Changelog

All notable structural and curriculum changes to the `Practice` AI Engineering workspace are documented here.

## [2.2.0] - 2026-12-30 — Full Quest Curriculum Build (Phases 2–7 & Side-Quests)

### Added
- **Phase 2 (`02-mathematics-for-ai/`):** Upgraded all 7 remaining modules (`01`–`05`, `07`, `08`) with Quest lessons, plots, tests, boss fights, and Arcade A1.
- **Phase 3 (`03-classical-ml/`):** Upgraded all 12 remaining modules (`01`, `03`–`13`) including k-NN, Naive Bayes, SVM, Gradient Boosting, NYC Taxi data, and Arcade A3.
- **Phase 4 (`04-deep-learning/`):** Upgraded all 9 remaining modules (`02`–`10`) including micrograd backprop, CNNs (Arcade A4), attention heatmaps, Tiny GPT (Arcade A5), DDP/ZeRO, and INT8 quantization.
- **Phase 5:** New chapters `18-nlp/` (6 lessons + A9), `19-generative-models/` (5 lessons + A6), and upgraded `17-specializations/01-reinforcement-learning/` (6 lessons + A7).
- **Phases 6–7:** `00-overview/00-start-here-ai-for-everyone/`, `06-genai-llm/00` & `07-alignment-and-rlhf/` + enriched `01/04/06`, `08-computer-vision/13-capstone-busbar-counter/` (Arcade A10) + enriched `01/02/04`, and `20-ai-strategy-and-system-design/` (7 lessons).
- **Remaining Enrichments:** Enriched `10-devops-mlops/05` & `06`, all remaining `08-computer-vision` modules (`03`, `05`–`07`, `09`–`12`), added `11-security-governance/07-responsible-ai-and-fairness/`, converted 69 course PDFs in `_sources/_converted/courses/`, and generated 65 interactive `lab.ipynb` notebooks.
- **Side-Quests & Arcade:** `01-foundations/04-python-programming/dojo/` (7 belts), `01-foundations/07-c-for-ai-engineers/`, `05-data-engineering/09-sql-server-mastery/` (Arcade A8), and `12-projects/arcade/`.

## [2.1.0] - 2026-12-30 — Phase 0 Housekeeping & Phase 1 Playful Quest Pilots

### Added
- `_professor-review/05-playful-lesson-template-and-sample.md`: 10-section Quest lesson blueprint + worked sample.
- `tools/check_catalog.py`, `tools/run_tests.py`, `tools/progress.py`, `Makefile`, `requirements/core.txt`.
- `13-learning-management/progress.yaml`, `journal/README.md`, and `source-coverage.md`.
- **3 Playful Quest Pilots** (with `lesson.md`, Track A `src/scratch.py`, Track B `src/real_tool.py`, `tests/test_quest.py`, `boss-fight/`, `assets/*.png`, and `cards.csv`):
  - `02-mathematics-for-ai/06-optimization` ("Rolling Down the Hill")
  - `03-classical-ml/02-regression` ("The Taxi Tip Oracle" · Arcade A2)
  - `04-deep-learning/01-neural-network-fundamentals` ("Build a Brain From Lego")

### Changed
- Moved 9 root meta-reports into `_meta/`.
- Reorganized `newwww/` → `_sources/` (git-ignored) and deduplicated 6 extra `AdventureWorksDW.bak` files.
- Updated `README.md`, `CATALOG.md`, `00-overview/roadmap.md`, and `.gitignore` to match the real 18-chapter tree.

## [2.0.0] - 2026-12-29 — Comprehensive Curriculum & Architecture Transformation

### Added
- `AUDIT_REPORT.md`: Full module-by-module audit and classification (`KEEP`, `EXPAND`, `RESTRUCTURE`, `MERGE`, `REPLACE`).
- `02-mathematics-for-ai/` (8 modules): Linear Algebra, Differential Calculus, Multivariable Calculus, Probability Theory, Statistical Inference, Optimization, Information Theory, Numerical Computing — with formal derivations, symbol tables, worked numerical examples, worksheets/solutions, labs, assignments, runnable `code/experiments.py`, pure-Python implementations, and unit tests.
- `03-classical-ml/` (10 modules): ML Fundamentals, Regression, Classification, Tree-Based Models, Clustering, Dimensionality Reduction, Model Evaluation, Feature Engineering, Model Selection, Statistical Learning.
- `04-deep-learning/` (8 modules): Neural Network Fundamentals, Backpropagation, Optimization & Training, CNN Architectures, Sequence Models, Attention Mechanisms, Transformers, PyTorch Engineering.
- `05-data-engineering/07-distributed-data-processing/` & `08-streaming-systems/` (Kafka, consumer groups, offsets, delivery semantics, schema evolution, data contracts).
- `06-genai-llm/01-llm-fundamentals/` & `06-llm-evaluation/`.
- `07-rag/01-information-retrieval/` (inverted index, TF-IDF, BM25, ANN, ranking metrics, cross-encoder reranking, late interaction).
- `08-computer-vision/` expanded from 2 to 12 modules: Image Fundamentals, Image Processing (convolution, morphology, Fourier, camera geometry), Deep Learning for Vision, Object Detection, Segmentation & Tracking (Kalman, Hungarian, ByteTrack), Dataset Engineering, Vision Evaluation, OCR & Document Vision, Vision-Language Models, Video Analytics, Model Optimization (ONNX/TensorRT), Edge AI & DeepStream.
- `09-apis-backend/03-software-architecture/` & `09-distributed-systems/`.
- `10-devops-mlops/04-cloud-networking-and-iam/` & `08-gpu-computing-infrastructure/`.
- `11-security-governance/` expanded from 1 to 6 modules: Application Security, AuthN/AuthZ, Infrastructure Security, LLM Security, Data Privacy & Governance, Model Supply Chain Security.
- `12-projects/00-mini-projects/` and `12-projects/P11-industrial-ai-platform/`; upgraded `P01`–`P10` with 3-stage maturity specifications.
- `13-learning-management/mastery-matrix.md`, `study-schedule.md`, and `assessment-strategy.md`.
- `14-reference/`: `master-glossary.md`, `formula-reference.md`, `commands-reference.md`, `architecture-patterns.md`, `reading-list.md`, `research-papers.md`.
- `FINAL_TRANSFORMATION_REPORT.md`.

### Changed / Migrated
- Renumbered top-level chapters from `00`–`10` to `00`–`14` to insert Mathematics (`02`), Classical ML (`03`), Deep Learning (`04`), and Reference (`14`).
- Consolidated `01-foundations` from 9 modules to 6 (`01-computer-systems-and-os`, `02-networking-fundamentals`, `03-git-shell-and-tooling`, `04-python-programming`, `05-python-scientific-computing`, `06-software-engineering`).
- Migrated `01-foundations/02-linux` -> `10-devops-mlops/01-linux-operations`.
- Archived `01-foundations/09-ml-dl-math` -> `12-projects/00-mini-projects/MP9-ml-dl-math-legacy` and replaced its compressed overview with dedicated chapters `02`, `03`, and `04`.
- Updated sibling imports in `09-apis-backend/11-integration-capstone` from `02-data` to `05-data-engineering`.

# Project Learning Map (Mini-Projects -> Major Projects `P01`–`P11`)

This map connects every Level 3 mini-project to its prerequisite modules, reinforced concepts, engineering capabilities, and target Level 4 major projects (`P01`–`P11`).

| Mini-Project | Prerequisite Modules | Concepts Reinforced | Engineering Capabilities | Feeds Major Project(s) |
|---|---|---|---|---|
| `MP1`–`MP5` (`01-foundations`) | `01-foundations/01..03`, `10-devops-mlops/01` | Shell, permissions, Bash, Git, TCP/HTTP sockets | CLI automation, debugging, version control | `P01`–`P11` (all) |
| `MP6`–`MP8` (`01-foundations`) | `01-foundations/04..06` | Python OOP, NumPy/pandas, typing, `pytest`, CI | Clean packaged Python libraries | `P01`, `P02`, `P04` |
| `DMP1`–`DMP4` (`05-data-engineering`) | `05-data-engineering/01..04` | SQL/FTS5, Redis caching, Parquet/DuckDB, DAGs | Storage, caching, idempotent pipelines | `P02`, `P03`, `P09`, `P10` |
| `DMP5`–`DMP6` (`05-data-engineering`) | `05-data-engineering/05..06` | PDF/HTML parsing, PII redaction, leak-free splits | Document ingestion & dataset QA | `P02`, `P03`, `P05`, `P10` |
| `mini-project-active-learning` (`05-data-engineering`) | `05-data-engineering/06`, `08-computer-vision/06` | Predictive entropy, group-leakage guard, HITL | Cost-effective annotation selection | `P04`, `P05`, `P11` |
| `mini-project-timeseries-anomaly` (`03-classical-ml`) | `03-classical-ml/11` | Exponential smoothing, rolling z-score, sMAPE | Streaming telemetry forecasting & alerts | `P09`, `P11` |
| `mini-project-xai-dashboard` (`03-classical-ml`) | `03-classical-ml/12` | Exact Shapley values, efficiency axiom, attribution | Model debugging & auditability | `P01`, `P09` |
| `mini-project-selective-abstention` (`03-classical-ml`) | `03-classical-ml/13` | ECE, conformal thresholds, abstention | Safe uncertainty-aware gating | `P03`, `P07`, `P10` |
| `AP1`–`AP9` (`09-apis-backend`) | `09-apis-backend/01..11` | FastAPI, async, SSE, auth, SQLAlchemy, outbox, Redis | Production multi-tenant backend services | `P01`, `P03`, `P04`, `P10`, `P11` |
| `06-genai-llm` labs (`02`–`05`) | `06-genai-llm/01..06` | Structured JSON repair, KV sizing, LoRA gates, MCP | Reliable LLM clients & bounded agents | `P02`, `P06`, `P07` |
| `07-rag` labs (`02`–`05`) | `07-rag/01..05` | BM25+dense RRF, ACLs, Recall/nDCG, ablations | Grounded, access-controlled retrieval | `P02`, `P03`, `P05`, `P10`, `P11` |
| `08-computer-vision` labs (`01`, `08`) | `08-computer-vision/01..12` | Letterbox, IoU/NMS, CER/WER, ColPali MaxSim | Vision & multimodal document pipelines | `P04`, `P05`, `P10`, `P11` |
| `10-devops-mlops` labs (`02`–`07`) | `10-devops-mlops/02..08` | Docker, OIDC CI, RED/SLO, registry, K8s | Containerized, observable deployments | `P01`, `P08`, `P09`, `P10`, `P11` |
| `11-security-governance` `sec_lab` | `11-security-governance/01..06` | SSRF, RBAC, prompt-injection, PII, supply chain | Defense-in-depth AI security | `P03`, `P07`, `P09`, `P10`, `P11` |
| `mini-project-offline-voice-assistant` (`15-speech`) | `15-speech-and-audio-ai/01..06` | Energy VAD, CTC collapse, ring buffer, latency | Offline streaming voice-turn pipeline | `P07` (voice extension) |
| `mini-project-robot-sim` (`16-robotics`) | `16-robotics-and-edge-ai/01..05` | Back-projection, collision check, RT deadlines | Simulated perception-to-control loop | `P11` (edge/industrial extension) |

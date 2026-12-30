# Mini-Project: Sensor Forecasting & Anomaly Detection Pipeline

1. **Problem Statement:** Build a streaming-safe exponential smoothing forecaster and rolling z-score anomaly detector for industrial sensor telemetry. (see [problem-statement.md](problem-statement.md))
2. **Why This Problem Matters:** Detecting equipment drift and spikes early prevents costly downtime while avoiding false alarms from normal seasonality.
3. **Expected Learning Outcomes:** Apply Exponential smoothing, rolling mean/std, sMAPE, leak-free windowing in a complete, tested Python package.
4. **Prerequisite Modules:** - `03-classical-ml/11-time-series-and-forecasting` (see [prerequisites.md](prerequisites.md))
5. **Concepts Applied:** Exponential smoothing, rolling mean/std, sMAPE, leak-free windowing
6. **Functional Requirements:** See [requirements.md](requirements.md)
7. **Non-Functional Requirements:** Deterministic execution, explicit input validation, zero external dependencies.
8. **Input / Output Specifications:** Defined in `implementation/pipeline.py` docstrings.
9. **Architecture Guidance:** See [architecture.md](architecture.md)
10. **Implementation Milestones:** (1) Read `problem-statement.md`, (2) Implement `implementation/pipeline.py`, (3) Pass `tests/test_mini_project.py`, (4) Run `experiments/`.
11. **Testing Requirements:** Normal, boundary, and invalid-input tests in `tests/`.
12. **Evaluation Metrics:** See [evaluation.md](evaluation.md)
13. **Expected Deliverables:** See [expected-deliverables.md](expected-deliverables.md)
14. **Extension Challenges:** See [extension-challenges.md](extension-challenges.md)
15. **Common Mistakes & Failure Modes:** Silent NaN/zero-division propagation; peeking at `solution/` before attempting `implementation/`.
16. **Estimated Completion Time:** 3–5 hours
17. **Completion Checklist:**
    - [ ] Implemented `implementation/pipeline.py` independently
    - [ ] All tests pass
    - [ ] Connected to `P11-industrial-ai-platform`

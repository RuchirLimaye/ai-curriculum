# Mini-Project: Active Learning & Label Quality Pipeline

1. **Problem Statement:** Build an uncertainty-sampling active learning selector that ranks unlabeled items by predictive entropy and checks for group leakage. (see [problem-statement.md](problem-statement.md))
2. **Why This Problem Matters:** Labeling every sample wastes budget; querying the highest-uncertainty items accelerates model accuracy per annotation dollar.
3. **Expected Learning Outcomes:** Apply Predictive entropy, uncertainty sampling, group leakage check in a complete, tested Python package.
4. **Prerequisite Modules:** - `05-data-engineering/06-datasets-and-quality`, `08-computer-vision/06-dataset-engineering` (see [prerequisites.md](prerequisites.md))
5. **Concepts Applied:** Predictive entropy, uncertainty sampling, group leakage check
6. **Functional Requirements:** See [requirements.md](requirements.md)
7. **Non-Functional Requirements:** Deterministic execution, explicit input validation, zero external dependencies.
8. **Input / Output Specifications:** Defined in `implementation/active.py` docstrings.
9. **Architecture Guidance:** See [architecture.md](architecture.md)
10. **Implementation Milestones:** (1) Read `problem-statement.md`, (2) Implement `implementation/active.py`, (3) Pass `tests/test_mini_project.py`, (4) Run `experiments/`.
11. **Testing Requirements:** Normal, boundary, and invalid-input tests in `tests/`.
12. **Evaluation Metrics:** See [evaluation.md](evaluation.md)
13. **Expected Deliverables:** See [expected-deliverables.md](expected-deliverables.md)
14. **Extension Challenges:** See [extension-challenges.md](extension-challenges.md)
15. **Common Mistakes & Failure Modes:** Silent NaN/zero-division propagation; peeking at `solution/` before attempting `implementation/`.
16. **Estimated Completion Time:** 3–5 hours
17. **Completion Checklist:**
    - [ ] Implemented `implementation/active.py` independently
    - [ ] All tests pass
    - [ ] Connected to `P04-vision-service`

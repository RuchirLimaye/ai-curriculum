# Mini-Project: Selective Classification & Abstention Engine

1. **Problem Statement:** Build a probability-calibrated selective classifier that computes ECE and abstains when confidence falls below a threshold. (see [problem-statement.md](problem-statement.md))
2. **Why This Problem Matters:** High-stakes AI systems must say "I do not know" and escalate to humans when predictions are uncertain.
3. **Expected Learning Outcomes:** Apply ECE, coverage vs selective accuracy, abstention threshold in a complete, tested Python package.
4. **Prerequisite Modules:** - `03-classical-ml/13-calibration-and-uncertainty` (see [prerequisites.md](prerequisites.md))
5. **Concepts Applied:** ECE, coverage vs selective accuracy, abstention threshold
6. **Functional Requirements:** See [requirements.md](requirements.md)
7. **Non-Functional Requirements:** Deterministic execution, explicit input validation, zero external dependencies.
8. **Input / Output Specifications:** Defined in `implementation/selective.py` docstrings.
9. **Architecture Guidance:** See [architecture.md](architecture.md)
10. **Implementation Milestones:** (1) Read `problem-statement.md`, (2) Implement `implementation/selective.py`, (3) Pass `tests/test_mini_project.py`, (4) Run `experiments/`.
11. **Testing Requirements:** Normal, boundary, and invalid-input tests in `tests/`.
12. **Evaluation Metrics:** See [evaluation.md](evaluation.md)
13. **Expected Deliverables:** See [expected-deliverables.md](expected-deliverables.md)
14. **Extension Challenges:** See [extension-challenges.md](extension-challenges.md)
15. **Common Mistakes & Failure Modes:** Silent NaN/zero-division propagation; peeking at `solution/` before attempting `implementation/`.
16. **Estimated Completion Time:** 3–5 hours
17. **Completion Checklist:**
    - [ ] Implemented `implementation/selective.py` independently
    - [ ] All tests pass
    - [ ] Connected to `P03-production-rag`

# Mini-Project: Model Explanation Dashboard (Tabular SHAP + Attribution Audit)

1. **Problem Statement:** Build an attribution auditor computing exact linear Shapley values, efficiency-axiom checks, and top-k feature drivers. (see [problem-statement.md](problem-statement.md))
2. **Why This Problem Matters:** Stakeholders and engineers need faithful per-prediction attributions and automated sanity checks to catch spurious features.
3. **Expected Learning Outcomes:** Apply Shapley efficiency axiom, local attribution, top-driver ranking in a complete, tested Python package.
4. **Prerequisite Modules:** - `03-classical-ml/12-explainable-ai` (see [prerequisites.md](prerequisites.md))
5. **Concepts Applied:** Shapley efficiency axiom, local attribution, top-driver ranking
6. **Functional Requirements:** See [requirements.md](requirements.md)
7. **Non-Functional Requirements:** Deterministic execution, explicit input validation, zero external dependencies.
8. **Input / Output Specifications:** Defined in `implementation/xai_dash.py` docstrings.
9. **Architecture Guidance:** See [architecture.md](architecture.md)
10. **Implementation Milestones:** (1) Read `problem-statement.md`, (2) Implement `implementation/xai_dash.py`, (3) Pass `tests/test_mini_project.py`, (4) Run `experiments/`.
11. **Testing Requirements:** Normal, boundary, and invalid-input tests in `tests/`.
12. **Evaluation Metrics:** See [evaluation.md](evaluation.md)
13. **Expected Deliverables:** See [expected-deliverables.md](expected-deliverables.md)
14. **Extension Challenges:** See [extension-challenges.md](extension-challenges.md)
15. **Common Mistakes & Failure Modes:** Silent NaN/zero-division propagation; peeking at `solution/` before attempting `implementation/`.
16. **Estimated Completion Time:** 3–5 hours
17. **Completion Checklist:**
    - [ ] Implemented `implementation/xai_dash.py` independently
    - [ ] All tests pass
    - [ ] Connected to `P01-dockerised-ml-api`

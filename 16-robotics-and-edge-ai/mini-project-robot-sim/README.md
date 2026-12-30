# Mini-Project: Simulated Robot Perception & Control Pipeline

1. **Problem Statement:** Build a 2D robot simulation combining RGB-D back-projection, collision-free path checking, and real-time deadline verification. (see [problem-statement.md](problem-statement.md))
2. **Why This Problem Matters:** Simulating perception, collision checking, and timing budgets catches integration bugs before deploying to physical hardware.
3. **Expected Learning Outcomes:** Apply Back-projection, collision checking, deterministic loop deadline in a complete, tested Python package.
4. **Prerequisite Modules:** - `16-robotics-and-edge-ai/01..05` (see [prerequisites.md](prerequisites.md))
5. **Concepts Applied:** Back-projection, collision checking, deterministic loop deadline
6. **Functional Requirements:** See [requirements.md](requirements.md)
7. **Non-Functional Requirements:** Deterministic execution, explicit input validation, zero external dependencies.
8. **Input / Output Specifications:** Defined in `implementation/sim.py` docstrings.
9. **Architecture Guidance:** See [architecture.md](architecture.md)
10. **Implementation Milestones:** (1) Read `problem-statement.md`, (2) Implement `implementation/sim.py`, (3) Pass `tests/test_mini_project.py`, (4) Run `experiments/`.
11. **Testing Requirements:** Normal, boundary, and invalid-input tests in `tests/`.
12. **Evaluation Metrics:** See [evaluation.md](evaluation.md)
13. **Expected Deliverables:** See [expected-deliverables.md](expected-deliverables.md)
14. **Extension Challenges:** See [extension-challenges.md](extension-challenges.md)
15. **Common Mistakes & Failure Modes:** Silent NaN/zero-division propagation; peeking at `solution/` before attempting `implementation/`.
16. **Estimated Completion Time:** 4–6 hours
17. **Completion Checklist:**
    - [ ] Implemented `implementation/sim.py` independently
    - [ ] All tests pass
    - [ ] Connected to `P11-industrial-ai-platform`

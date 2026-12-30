# Mini-Project: Offline Voice Assistant (Streaming VAD + ASR + TTS)

1. **Problem Statement:** Build an offline, zero-dependency voice-turn pipeline combining energy VAD, ring-buffer chunking, mock streaming CTC ASR, and TTS latency budgeting. (see [problem-statement.md](problem-statement.md))
2. **Why This Problem Matters:** Voice interfaces fail in production when silent frames trigger ASR hallucinations or barge-in fails to cancel outbound audio.
3. **Expected Learning Outcomes:** Apply VAD, PCM energy, CTC greedy collapse, AudioRingBuffer, E2E turn latency in a complete, tested Python package.
4. **Prerequisite Modules:** - `15-speech-and-audio-ai/01..06` (see [prerequisites.md](prerequisites.md))
5. **Concepts Applied:** VAD, PCM energy, CTC greedy collapse, AudioRingBuffer, E2E turn latency
6. **Functional Requirements:** See [requirements.md](requirements.md)
7. **Non-Functional Requirements:** Deterministic execution, explicit input validation, zero external dependencies.
8. **Input / Output Specifications:** Defined in `implementation/voice_assistant.py` docstrings.
9. **Architecture Guidance:** See [architecture.md](architecture.md)
10. **Implementation Milestones:** (1) Read `problem-statement.md`, (2) Implement `implementation/voice_assistant.py`, (3) Pass `tests/test_mini_project.py`, (4) Run `experiments/`.
11. **Testing Requirements:** Normal, boundary, and invalid-input tests in `tests/`.
12. **Evaluation Metrics:** See [evaluation.md](evaluation.md)
13. **Expected Deliverables:** See [expected-deliverables.md](expected-deliverables.md)
14. **Extension Challenges:** See [extension-challenges.md](extension-challenges.md)
15. **Common Mistakes & Failure Modes:** Silent NaN/zero-division propagation; peeking at `solution/` before attempting `implementation/`.
16. **Estimated Completion Time:** 3–6 hours
17. **Completion Checklist:**
    - [ ] Implemented `implementation/voice_assistant.py` independently
    - [ ] All tests pass
    - [ ] Connected to `P07-agentic-assistant-mcp`

# 03 - RAG Evaluation: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Separate diagnostics:** End-to-end scores hide whether failures are due to missing chunks (parsing/chunking/retrieval) or unfaithful generation (prompt/LLM).
2. **Recall@5 vs MRR:** If Pipeline A puts the gold chunk at rank `1` (`RR=1.0`) and Pipeline B puts it at rank `5` (`RR=0.2`), both have `Recall@5 = 1.0`, but Pipeline A has 5× better `MRR`.
3. **Unanswerable questions:** Verify the bot abstains (`"I don't know"`) rather than hallucinating plausible-sounding nonsense when evidence is absent.
4. **LLM-judge biases:** Verbosity bias (penalize/control length), position bias (swap A/B order and average), self-preference bias (use a strong independent judge and calibrate against human labels).
5. **Deterministic CI first:** Fast, zero-cost, 100% reproducible, and catches regressions before spending tokens on LLM-as-judge.

## Part B: Coding & Math
1. **MRR:** `(1/1 + 1/3 + 0) / 3 = (1.3333) / 3 ≈ 0.4444`.
2. **nDCG@3:** `DCG@3 = 0/log2(2) + 1/log2(3) + 0/log2(4) = 1 / 1.58496 ≈ 0.6309`. `IDCG@3 = 1/log2(2) = 1.0`. `nDCG@3 ≈ 0.6309`.
3–5. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **High Recall@5, low MRR:** The right chunk is in the top 5, but buried at ranks 3–5. Add a **cross-encoder reranker** to push the best chunk to rank 1.
2. **Position bias:** The LLM judge favors whichever answer appears first (or second). Always randomize/swap A/B order and average.
3. **Missing unanswerable slice:** Add an explicit `answerable=False` slice to the golden set and gate on `refusal_accuracy`.

## Part D: Design
- **Dataset:** 70 answerable (including tables/IDs/multi-hop), 20 unanswerable, 10 cross-tenant ACL probes.
- **PR Gate:** Deterministic run on all 100 (`Recall@5`, `MRR`, `citation_precision`, `refusal_accuracy`, `leak_rate == 0`); nightly or pre-release LLM-as-judge faithfulness check calibrated against 40 human labels.

## Part E: Quick quiz
1. `0.5` (`1 / 2`).
2. Faithfulness (or groundedness).
3. `0.0` (`0%`).
4. RAGAS, DeepEval (or promptfoo, TruLens, Langfuse).
5. `nDCG@k`.

# 03 - RAG Evaluation: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why is grading only end-to-end answer text insufficient for debugging a RAG system?
2. What is the difference between **Recall@5** and **MRR**? Give an example where both pipelines have `Recall@5 = 1.0` but different `MRR`.
3. Why must your golden evaluation set include **unanswerable** questions?
4. Name three biases that affect **LLM-as-judge** scoring and how to mitigate them.
5. Why should deterministic checks (retrieval metrics, citation IDs, refusal rate) run on every PR before LLM-as-judge?

## Part B: Coding & Math
1. **MRR math:** Across 3 queries, the first relevant chunk appears at ranks `1`, `3`, and `not found`. Compute `MRR`.
2. **nDCG math:** For top-3 results with binary relevance `[0, 1, 0]` (and 1 total relevant doc), compute `DCG@3`, `IDCG@3`, and `nDCG@3`.
3. Implement `recall_at_k(retrieved_ids, gold_ids, k)` and `reciprocal_rank(retrieved_ids, gold_ids)`.
4. Implement `ndcg_at_k(retrieved_ids, gold_relevance, k)`.
5. Implement `check_ci_gate(baseline_metrics, candidate_metrics, max_drop=0.02)` that blocks regressions on `recall_at_k`, `mrr`, or `refusal_accuracy`.

## Part C: Debug these
1. `Recall@5` jumped from `0.62` to `0.91` after adding hybrid search, yet `MRR` stayed at `0.35`. What does that tell you, and what component should you add next?
2. Your LLM-as-judge gives Pipeline B a higher score than Pipeline A 70% of the time—until you swap their order `(B, A)` and it prefers Pipeline A! What bias occurred?
3. A PR passes 100% on answerable questions, so it's merged—and immediately starts hallucinating answers to out-of-scope questions in production. What slice was missing from the eval set?

## Part D: Design
Design a CI evaluation suite for a production RAG API (`100` golden queries) covering retrieval, citations, refusals, latency/cost budgets, and LLM-as-judge calibration.

## Part E: Quick quiz
1. Value of `MRR` when the relevant doc is at rank 2?
2. Term for claims in an answer being supported by the retrieved context?
3. What should `cross_tenant_leak_rate` always equal?
4. Name two RAG evaluation frameworks.
5. Which metric accounts for graded relevance and rank decay?

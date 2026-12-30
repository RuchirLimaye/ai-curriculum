# 03 - RAG Evaluation & Debugging: Notes

> **Prerequisites:** [01-rag-pipeline](../02-rag-pipeline/notes.md), [02-vector-databases](../03-vector-databases/notes.md), [02-data/06-datasets-and-quality](../../05-data-engineering/06-datasets-and-quality/notes.md) (DMP6).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [04-advanced-rag-patterns](../05-advanced-rag-patterns/notes.md), [P02](../../12-projects/P02-basic-rag/README.md), [P03](../../12-projects/P03-production-rag/README.md)

## Contents
1. Why evaluate retrieval and generation separately
2. Retrieval metrics (`Recall@k`, `MRR`, `nDCG@k`, Context Precision/Recall)
3. Generation & safety metrics (Faithfulness, Citation Precision, Refusal Accuracy)
4. Building a golden evaluation set
5. LLM-as-judge calibration & bias control
6. CI regression gates & online feedback
7. Systematic debugging playbook

---

## 1. Evaluate retrieval and generation separately [Must]

```mermaid
flowchart LR
    Q[Question] --> RET[Retrieval]
    RET --> GEN[Generation]
    GEN --> A[Answer]
    RET -.-> M1[Recall@k, MRR, nDCG@k<br/>Context Precision / Recall]
    GEN -.-> M2[Faithfulness, Citation Precision<br/>Answer Relevance, Refusal Accuracy]
    A -.-> M3[Correctness vs Golden<br/>p95 Latency, $/query]
```

If you only grade the final answer, you won't know whether a failure came from missing chunks (retrieval/parsing) or a bad prompt/model (generation).

---

## 2. Retrieval metrics [Must]
- **`Recall@k` / `HitRate@k`:** Fraction of queries where at least one (or all) gold chunks appear in the top `k` results. Measures whether the retriever *found* the evidence.
- **`MRR` (Mean Reciprocal Rank):** $\frac{1}{|Q|} \sum_{q \in Q} \frac{1}{\text{rank}_q}$ where $\text{rank}_q$ is the 1-based position of the first relevant chunk (`0` if absent). Rewards putting the right chunk at rank 1 instead of rank 5.
- **`nDCG@k`:** Normalized Discounted Cumulative Gain—accounts for graded relevance (e.g., `2` = exact answer, `1` = partial context) and position decay ($\frac{1}{\log_2(\text{rank}+1)}$).
- **Context Precision / Context Recall (RAGAS):** LLM/NLI-based checks on whether retrieved chunks are relevant (low noise) and cover all claims in the reference answer.

---

## 3. Generation & safety metrics [Must]
- **Faithfulness (Groundedness):** Are all factual claims in the answer supported by the retrieved chunks?
- **Citation Precision:** Fraction of `[chunk_id]` tags in the answer that exist in `retrieved_ids` and actually support the sentence.
- **Refusal Accuracy:** On unanswerable queries (where the corpus has no answer), does the system abstain (`"I don't know"`) instead of hallucinating?
- **Cross-tenant Leak Rate:** Must be `0.0%` on adversarial multi-tenant test cases.

---

## 4. Building a golden evaluation set [Must]
1. Collect **50–200 real questions** (from SMEs or anonymized logs).
2. Label **expected `chunk_id`s** (for retrieval) and a **reference answer** (for generation).
3. Include **hard slices**: acronyms/error codes, tables, multi-hop questions, negation, and **unanswerable** questions.
4. Freeze the dataset in version control (`eval_v1.jsonl` + dataset card per [DMP6](../../05-data-engineering/06-datasets-and-quality/notes.md)); never optimize directly on the test split.

---

## 5. LLM-as-judge calibration & bias control [Should]
Tools like **RAGAS**, **DeepEval**, **promptfoo**, **Langfuse**, and **Phoenix** use an LLM judge for faithfulness/relevancy. Guard against:
- **Verbosity bias:** Judges prefer longer answers.
- **Position bias:** In A/B pairwise judging, swap `(A, B)` and `(B, A)` and average.
- **Calibration:** Check judge agreement (e.g., Cohen's $\kappa$ / % agreement) against 30–50 human-labeled examples before trusting it in CI.

---

## 6. CI regression gates & online feedback
- Run deterministic retrieval + citation + refusal checks on **every PR** (fast, zero/low API cost).
- Block merge if `Recall@k`, `MRR`, or `refusal_accuracy` drops below baseline thresholds, or if p95 latency / token cost regresses.
- In production, join user thumbs-up/down with trace IDs to harvest new golden test cases.

---

## 7. Debugging playbook

| Symptom | Likely root cause | Fix |
|---|---|---|
| Right doc never retrieved (`Recall@k` low) | Bad parsing/chunking, embedding mismatch | Inspect raw chunks from DMP5; add hybrid BM25 + RRF |
| Retrieved at rank 4–5 but ignored | Context too long / lost-in-the-middle | Rerank top-50 -> top-5; tighten context order |
| Hallucination despite good retrieval | Weak grounding prompt / `temperature > 0` | Set `temperature=0`, require citations, verify IDs |
| Tables/numbers wrong | Table split across chunks or mangled | Table-aware parsing / VLM extraction |
| Acronyms/IDs missed | Dense-only retrieval | Add BM25/FTS5 + RRF |
| Stale answers | Old chunks not deleted on doc update | Delete-by-`doc_id` on re-ingest |

---

## Checklist
- [ ] Separate retrieval (`Recall@k`, `MRR`, `nDCG@k`) from generation/refusal metrics
- [ ] Build a frozen golden eval set with answerable + unanswerable + multi-tenant cases
- [ ] Implement a CI gate comparing candidate vs baseline metrics
- [ ] Use the debugging playbook to fix one failure mode and record the before/after delta

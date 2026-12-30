# 03 - RAG Evaluation: Cheatsheet

## Retrieval vs. generation
- **Retrieval:** `Recall@k`, `MRR`, `nDCG@k` (did we fetch the right chunks, and how high?).
- **Generation:** Faithfulness, Citation Precision, Refusal Accuracy (`"I don't know"` when unanswerable).
- **Ops:** p50/p95 latency, cost/query, `0.0%` cross-tenant leak rate.

## Formulas
- `MRR = mean(1 / rank_of_first_relevant)` (`0` if not in top-k).
- `DCG@k = sum(rel_i / log2(i + 1))` for `i = 1..k`; `nDCG@k = DCG@k / IDCG@k`.

## Golden set must-haves
- 50–200 questions with `expected_chunk_ids` + `answerable: bool`.
- Hard slices: acronyms/IDs, tables, multi-hop, unanswerable, cross-tenant ACL probes.

## Quick debug rules
- Low `Recall@k` -> fix parsing, chunking, or add hybrid BM25 + RRF.
- High `Recall@k` + hallucinations -> fix prompt, `temperature=0`, rerank, citation check.

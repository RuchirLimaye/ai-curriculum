# 04 - Advanced RAG Patterns: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why is it a mistake to enable HyDE, Multi-Query, and GraphRAG all at once without running ablations?
2. Explain **Parent-Child (small-to-big)** retrieval and why it improves both retrieval precision and answer completeness.
3. When does **HyDE** help, and when can it actively **hurt** retrieval?
4. Why does standard top-k vector RAG fail on *"What are the main themes across all 10,000 customer tickets?"*, and how does **GraphRAG** solve it?
5. Why must a **semantic cache** include `tenant_id` in its lookup key?

## Part B: Coding & Math
1. Implement `parent_child_expand(child_ids, child_to_parent, parent_texts)` preserving order and deduplicating repeated parents.
2. Implement `route_query(query)` returning `"sql"` for structured/aggregate questions (`how many`, `total`, `average`, `count`) and `"vector"` for policy/prose questions.
3. Implement `corrective_retrieve(query, retrieve_fn, rewrite_fn, grade_fn, max_rewrites=1)` that stops early if relevant chunks are found, rewrites up to `max_rewrites` times if not, and returns `[]` (abstain) if still irrelevant.

## Part C: Debug these
1. You enabled HyDE for an internal API docs bot. Queries like `"What does ERR_409 mean?"` now perform *worse* than baseline. Why?
2. Tenant A asks `"What is our Q4 revenue?"` and gets Tenant B's cached answer from Redis semantic cache! What bug caused this?
3. Your Corrective RAG loop has no `max_rewrites` cap; on an unanswerable query it runs 40 LLM rewrite calls and times out after 30 seconds. What is missing?

## Part D: Design
Design an ablation experiment for [P03 - Production RAG](../../12-projects/P03-production-rag/README.md):
- Baseline (hybrid RRF)
- Variant 1 (+ parent-child)
- Variant 2 (+ multi-query RRF)
- Variant 3 (+ corrective grader)
Specify the metrics (`Recall@5`, `MRR`, `p95_ms`, `tokens/query`) and the decision rule for keeping each variant.

## Part E: Quick quiz
1. Retrieval pattern that embeds small chunks but returns larger surrounding sections?
2. Pattern that embeds a hypothetical answer instead of the raw question?
3. Pattern that routes `"how many"` questions to a database instead of a vector index?
4. Maximum recommended rewrites in a Corrective RAG loop?
5. Key rule before adopting any advanced RAG pattern?

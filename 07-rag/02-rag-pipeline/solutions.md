# 01 - RAG Pipeline: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Separate evaluation:** If `Recall@k` is 0%, the LLM never saw the answer—tweaking prompts won't help. Separating them tells you whether to fix parsing/chunking/retrieval or generation/prompting.
2. **Pre-filter vs post-filter:** If Tenant B owns the top-5 global matches, post-filtering for Tenant A leaves 0 results even when Tenant A has relevant docs—and can leak existence/timing signals.
3. **Sparse vs dense + RRF:** BM25 beats dense embeddings on exact IDs, SKUs, acronyms, and rare terms. RRF merges ranked lists using `1 / (k + rank)` without needing incompatible cosine vs BM25 score calibration.
4. **Embedding model migration:** Query and document vectors live in incompatible vector spaces. Store `embedding_model` in metadata, build the new index/collection in parallel, verify evals, and atomically swap aliases.
5. **Empty retrieval short-circuit:** Calling the LLM with zero context invites parametric hallucination and wastes tokens/latency.
6. **Asymmetric prefixes:** Queries are short questions while passages are longer statements; prefixes align the bi-encoder's representation for asymmetric matching.
7. **Parent-child retrieval:** Small chunks match queries precisely; returning the larger parent section gives the LLM full surrounding context.
8. **Deduplication:** Duplicate chunks crowd out diverse evidence inside a fixed `top_k` / token budget.
9. **Metadata from DMP5:** `doc_id`, `chunk_id`, `section_path`, `page`, `source_uri`, `content_hash`, and `tenant_id`/`acl`.
10. **Two-stage retrieval:** Cross-encoders process `(query, chunk)` jointly (`O(N)` model passes), which is too slow for millions of chunks, so a fast bi-encoder + BM25 narrows candidates to `50` first.

## Part B: Coding & Math
1. `RRF(D) = 1/(60 + 1) + 1/(60 + 4) = 1/61 + 1/64 ≈ 0.01639 + 0.01563 = 0.03202`.
2–5. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Exact error code `E-402`:** Add sparse/keyword search (BM25/FTS5) and fuse with dense via RRF.
2. **Old + new policy cited:** Ingestion appended new chunks without deleting prior chunks for `doc_id="refund-policy.md"`. Delete-by-`doc_id` (or atomic version swap) before upserting.
3. **Post-filter recall collapse:** Filtering happened *after* `top_k=5`. Move `tenant_id` into the pre-filter before ranking/scoring.
4. **Indirect prompt injection:** Keep retrieved chunks in the `user` message inside escaped `<chunk>` delimiters, and instruct `system` to treat `<chunk>` contents as untrusted data only.
5. **High `Recall@5` but hallucinated numbers:** Retrieval is healthy; the **generation/prompt** layer is failing. Lower `temperature=0`, tighten grounding/refusal instructions, and verify citations against `retrieved_ids`.

## Part D: Design
- **Ingestion:** DMP5 (`docingest`) + AP9 outbox/worker; delete-by-`doc_id` on updates; store `tenant_id` / `department_acl` and `content_hash`.
- **Retrieval:** Hybrid dense + BM25 with RRF (`k=60`) and mandatory ACL pre-filter.
- **Generation:** Wrap chunks in `<chunk id="...">` tags, `temperature=0`, short-circuit empty retrieval, and verify every `[id]` in the response exists in `retrieved_ids`.
- **Eval:** Fixed 50-question set measuring `Recall@5`, citation validity rate, and refusal accuracy on unanswerable queries.

## Part E: Quick quiz
1. `60`.
2. Bi-encoder (vectors are pre-computed; query is embedded once).
3. *Before* `top_k` (pre-filter).
4. `"I don't know"` (short-circuit without calling the LLM).
5. `Recall@k` / `HitRate@k`.

# 04 - Advanced RAG Patterns: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Ablate first:** Stacking multiple LLM-calling patterns multiplies latency and cost while masking which component actually helped—or hurt.
2. **Parent-child:** Small child chunks match focused queries cleanly without dilution; returning the larger parent section gives the LLM full surrounding context.
3. **HyDE:** Helps when short/vague user queries lack vocabulary overlap with docs. Hurts on exact error codes/names (the LLM hallucinates plausible-looking wrong codes) and adds an extra LLM call to TTFT.
4. **GraphRAG:** Top-k vector search only inspects `k` local chunks (blind to corpus-wide counts/themes). GraphRAG builds community summaries over entity graphs to answer global queries.
5. **Tenant-scoped cache:** Without `tenant_id` in the cache key, semantically similar queries across tenants cause cross-tenant data leaks.

## Part B: Coding & Math
1–3. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **HyDE hurting `ERR_409`:** The LLM's hypothetical answer guessed wrong details for `ERR_409`, shifting the embedding away from the exact error table. Route/skip HyDE for code/ID queries or rely on BM25 + RRF.
2. **Cross-tenant semantic cache leak:** Cache lookup keyed only on query embedding without filtering by `tenant_id` first.
3. **Unbounded Corrective RAG:** Missing `max_rewrites` (e.g. `1–2`) and total latency/cost budget, plus short-circuit abstention when exhausted.

## Part D: Design
- Run all 4 variants on the exact same frozen 100-question golden set.
- Record `Recall@5`, `MRR`, `refusal_accuracy`, `p95_ms`, and `tokens/query` in an ablation table.
- Keep a variant *only* if it improves target metrics meaningfully (e.g., `+3%` Recall/MRR) within your latency/cost budget.

## Part E: Quick quiz
1. Parent-child (small-to-big).
2. HyDE.
3. Query routing (Text-to-SQL).
4. `1–2` rewrites.
5. Run a measured baseline + ablation first.

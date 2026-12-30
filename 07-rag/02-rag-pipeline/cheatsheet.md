# 01 - RAG Pipeline: Cheatsheet

## Pipeline stages
`ingest (DMP5) -> chunk + metadata -> embed + sparse index -> pre-filtered hybrid retrieve (RRF) -> rerank -> token-budgeted context -> LLM generate + cite -> verify`

## Key formulas
- **Cosine similarity (L2-normalized):** `sum(a[i] * b[i])`
- **Reciprocal Rank Fusion (RRF):** `score(d) = sum(1 / (k + rank_i(d)))`, default `k = 60`

## Defaults that work well
| Knob | Starting default |
|---|---|
| Chunk size | 400–800 tokens, 10–15% overlap |
| First-stage retrieval `k` | 20–50 (before rerank) |
| Final context chunks | 4–8 (fitting token budget) |
| Generation `temperature` | `0.0` |

## Non-negotiable invariants
1. **Pre-filter ACLs (`tenant_id`)** before `top_k`, never after.
2. **Wrap chunks in delimiters** (`<chunk id="...">...</chunk>`) inside `user` message; never in `system`.
3. **Short-circuit empty retrieval** to `"I don't know"` without calling the LLM.
4. **Deduplicate chunks** by `content_hash` / `chunk_id` before prompt assembly.
5. **Measure retrieval (`Recall@k`) and answer quality separately.**

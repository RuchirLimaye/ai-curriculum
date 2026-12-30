# 02 - Vector Databases: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Flat vs HNSW:** Below `~50k` vectors, flat search is sub-10ms, gives 100% recall, and avoids HNSW graph RAM/build overhead.
2. **HNSW knobs:** `M` = edges/node, `ef_construct` = build-time beam width, `ef_search` = query-time beam width (tunable **without** rebuilding).
3. **Normalized dot == cosine:** When $\|a\| = \|b\| = 1$, $\frac{a \cdot b}{\|a\|\|b\|} = a \cdot b$.
4. **Binary + rescore:** Binary vectors sit in RAM (`32×` smaller) to fetch `50` candidates fast via Hamming/XOR, then full `float32` vectors (from disk/mmap) rescore those `50` accurately down to `5`.
5. **5,000 tenants:** Use a **shared collection with an indexed `tenant_id` payload filter**; 5,000 separate HNSW graphs waste huge memory and file descriptors.
6. **Blue/green migration:** Create `docs_v2` (`1024`-dim), backfill all docs, run evals, atomically point alias `docs_live -> docs_v2`, then delete `docs_v1`.

## Part B: Coding & Math
1. **RAM math:**
   - Float32: `1,000,000 * 1536 * 4 B = 6,144,000,000 B ≈ 5.72 GB` (plus ~50% HNSW graph overhead).
   - Binary: `1,000,000 * 1536 / 8 B = 192,000,000 B ≈ 183 MB` (`32×` smaller).
2–4. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **900 ms filtered query:** Missing **payload index** on `tenant_id`, causing a sequential scan.
2. **Dimension mismatch:** A vector index has fixed dimension; you must create a new collection/index and swap via alias.
3. **Binary quantisation recall drop:** Missing **oversampling + exact float32 rescoring** on the top candidates.

## Part D: Design
- **Choice:** `pgvector` on Postgres 16 (already in stack, `<10M` vectors, ACID transactions with relational metadata) or `Qdrant` if advanced quantisation/sharding is needed soon.
- **Isolation & indexes:** `tenant_id` column + composite/payload index + `HNSW` index + `tsvector` GIN index for hybrid search.
- **Migration:** Versioned `collection_version` / blue-green table + view/alias swap.

## Part E: Quick quiz
1. `4×`.
2. `32×`.
3. `ef_search`.
4. Hamming distance.
5. `pgvector`.

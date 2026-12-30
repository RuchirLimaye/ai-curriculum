# 02 - Vector Databases & Search: Notes

> **Prerequisites:** [01-rag-pipeline](../02-rag-pipeline/notes.md), [02-data/01-sql-and-postgres](../../05-data-engineering/01-sql-and-databases/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [03-rag-evaluation](../04-rag-evaluation/notes.md), [P02 - Basic RAG](../../12-projects/P02-basic-rag/README.md), [P03 - Production RAG](../../12-projects/P03-production-rag/README.md)

## Contents
1. Exact vs. Approximate Nearest Neighbor (ANN) search
2. HNSW, IVF-PQ, and DiskANN trade-offs
3. Distance metrics & normalization
4. Vector quantisation (scalar, product, binary)
5. Choosing a vector database (decision flow)
6. Filtering (pre- vs. post-filter) & payload indexes
7. Multi-tenancy & blue/green embedding migrations

---

## 1. Exact vs. Approximate Nearest Neighbor (ANN) [Must]
- **Flat (exact) search:** Computes distance to every vector ($O(N \cdot d)$). 100% recall, zero index build time, great up to `~10k–50k` vectors.
- **ANN search:** Trades a small amount of recall (e.g., `97–99%` instead of `100%`) for sub-10ms latency at millions of vectors.

---

## 2. HNSW, IVF-PQ & DiskANN [Must]

| Index | How it works | Strengths | Weaknesses |
|---|---|---|---|
| **Flat** | Brute-force scan | 100% recall, no tuning | Too slow past ~50k–100k vectors |
| **HNSW** | Multi-layer navigable small-world graph | High recall (`98%+`), fast query | High RAM usage (vectors + graph links) |
| **IVF / IVF-PQ** | K-means Voronoi clusters + product quantisation | Much lower RAM at 10M–1B scale | Lower recall without tuning `nprobe` + rescore |
| **DiskANN** | Graph stored on SSD/NVMe with compressed RAM cache | Huge scale at low RAM cost | Slightly higher p95 latency than pure-RAM HNSW |

### Key HNSW knobs
- `M` (default `16–32`): Edges per node. Higher `M` = better recall + more RAM + slower build.
- `ef_construct` (default `100–200`): Search beam width at **index build** time.
- `ef_search` (query time): Search beam width at **query** time. Raise `ef_search` to trade latency for higher recall without rebuilding the index!

---

## 3. Distance metrics & normalization [Must]
- **Cosine similarity:** Angle between vectors ($\frac{a \cdot b}{\|a\|\|b\|}$). Invariant to vector length.
- **Dot product:** $a \cdot b$. **Identical to cosine** when vectors are L2-normalized (`||v|| = 1`), and faster to compute.
- **L2 (Euclidean):** $\|a - b\|_2$. Equivalent ranking to cosine/dot for unit-normalized vectors.

---

## 4. Vector quantisation [Should]
Stores compressed vectors in RAM to cut memory 4×–32×:
- **Scalar quantisation (SQ / int8):** Maps `float32` -> `int8` (**4×** RAM savings, `~99%` recall).
- **Binary quantisation:** Maps each dimension to 1 bit (`> 0 -> 1`, `<= 0 -> 0`, **32×** RAM savings). Use **oversampling + exact float32 rescore** (e.g. fetch top `50` by Hamming distance, rescore with float32 cosine to keep top `5`).
- **Product quantisation (PQ):** Splits vector into sub-vectors and stores codebook IDs (high compression, lower recall without rescoring).

---

## 5. Choosing a vector database

| DB | Type | Strengths | Consider when |
|---|---|---|---|
| **FAISS** | Library | Fast in-memory ANN/research | Prototypes, custom offline jobs |
| **Chroma** | Embedded/server | Zero-friction local dev | Small prototypes |
| **pgvector** | Postgres extension | ACID joins, SQL + vectors in one DB | Already on Postgres & `< ~10M` vectors |
| **Qdrant** | Dedicated vector DB | Rich payload filters, hybrid sparse+dense, quantisation | Production default choice |
| **OpenSearch / ES** | Search engine | Mature BM25 + kNN | Existing search cluster |
| **Milvus** | Distributed | Billion-scale sharding | Massive scale |

```mermaid
flowchart TD
    A[Need vector search] --> B{Already on Postgres<br/>and < ~10M vectors?}
    B -->|yes| PG[pgvector]
    B -->|no| C{Need managed / zero ops?}
    C -->|yes| PC[Pinecone / managed Qdrant]
    C -->|no| D{Billion scale?}
    D -->|yes| MV[Milvus]
    D -->|no| QD[Qdrant]
```

---

## 6. Filtering & payload indexes [Must]
- **Pre-filtering** (e.g., Qdrant/pgvector indexed payload filter): Evaluates `tenant_id = 'A'` during graph/index traversal. Must have a **payload index** on `tenant_id` / `doc_type` / `updated_at` so filtered queries don't fall back to full scans.
- **Selective filter trap:** If only `0.1%` of vectors match a filter, naive HNSW graph traversal can get disconnected; good engines automatically fall back to exact scan on the filtered subset.

---

## 7. Multi-tenancy & blue/green embedding migrations [Should]
- **Multi-tenancy:** Prefer **shared collection + `tenant_id` payload index** for thousands of small tenants; use **collection-per-tenant** only for large/regulated tenants needing physical isolation or custom retention.
- **Blue/green migration:** Never overwrite vectors in place when changing embedding models. Build `docs_v2`, verify `Recall@k`, swap collection alias `docs_live -> docs_v2`, then drop `docs_v1`.

---

## Checklist
- [ ] Benchmark HNSW / quantised search vs exact flat search for `Recall@k` and latency
- [ ] Explain cosine vs dot product vs L2 on normalized vectors
- [ ] Index payload fields (`tenant_id`) and explain why pre-filtering prevents leaks and recall collapse
- [ ] Design a zero-downtime blue/green embedding model migration using collection aliases

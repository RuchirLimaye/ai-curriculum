# 02 - Vector Databases: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. When is **exact (flat)** search better than **HNSW**?
2. What do HNSW parameters `M`, `ef_construct`, and `ef_search` control, and which one can you tune **without** rebuilding the index?
3. Why are cosine similarity and dot product identical when vectors are L2-normalized?
4. How does **binary quantisation + oversampling + exact rescore** cut RAM by 32× while recovering most of the lost recall?
5. Compare **shared collection + `tenant_id` payload filter** vs **collection-per-tenant** for 5,000 small SaaS customers.
6. Describe a zero-downtime **blue/green** migration when upgrading from a `384`-dim embedding model to a `1024`-dim model.

## Part B: Coding & Math
1. **RAM math:** Calculate raw float32 memory for `1,000,000` vectors of dimension `1536` (`4 bytes/float`). How much RAM does **binary quantisation** need for the same `1,000,000` vectors?
2. Implement `binarize(vec)` (bit-packed integer or `0/1` tuple) and `hamming_distance(a, b)`.
3. Implement `binary_search_with_rescore(query_vec, docs, top_k=3, oversample=10)` and verify recall against exact cosine search.
4. Implement `CollectionAliasRegistry` supporting `create_collection`, `swap_alias(alias, new_collection)`, and `search(alias, ...)`.

## Part C: Debug these
1. Your Qdrant/pgvector queries take `15 ms` globally, but when filtering `WHERE tenant_id = 'acme'`, latency jumps to `900 ms`. What is missing?
2. You switched your embedding model from `384`-dim to `768`-dim and tried upserting new chunks into the same collection. Why did the DB reject them (or worse, corrupt search)?
3. After enabling binary quantisation without rescoring, `Recall@5` dropped from `0.96` to `0.68`. What step is missing?

## Part D: Design
Design the vector storage layer for a multi-tenant B2B SaaS app with 2,000 tenants (total 4M chunks) already running PostgreSQL 16:
- Choice of vector DB (`pgvector` vs `Qdrant`) with justification
- Schema / payload indexes & tenant isolation
- Quantisation & blue/green re-indexing plan

## Part E: Quick quiz
1. Memory reduction factor of `float32 -> int8` scalar quantisation?
2. Memory reduction factor of `float32 -> 1-bit` binary quantisation?
3. HNSW parameter tuned at **query time**?
4. Distance metric used on binary-quantised bit vectors?
5. Postgres extension for vector search?

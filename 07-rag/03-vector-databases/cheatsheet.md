# 02 - Vector Databases: Cheatsheet

## Index selection
- `< 50k` vectors -> **Flat (exact)** is fast enough and 100% accurate.
- `50k – 10M` vectors -> **HNSW** (`M=16..32`, `ef_construct=100..200`, tune `ef_search` at query time).
- Tight RAM -> **Scalar (int8, 4×)** or **Binary (32×) + oversample + exact rescore**.

## Distance metrics
- L2-normalize vectors -> **Dot product == Cosine similarity** (fastest).

## DB quick pick
- Already on Postgres (`< 10M`) -> **pgvector** (`HNSW` + `tsvector`).
- Dedicated production vector DB -> **Qdrant** (hybrid, quantisation, payload indexes).

## Production invariants
- Create **payload indexes** on `tenant_id`, `acl`, `updated_at`.
- Use **collection aliases** (`docs_live`) for zero-downtime blue/green embedding upgrades.

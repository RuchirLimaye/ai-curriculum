# Vector Store, Quantisation & Alias Migration Mini-Project

**Module:** 04-rag / 02 Vector Databases | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `qdrant-client`, `pgvector` in `requirements.txt`)

## Goal
Implement and benchmark vector-database internals in pure Python: exact cosine search, 1-bit binary quantisation (`bit_count()` Hamming distance) with oversampling + float32 rescoring, payload pre-filtering (`tenant_id`), and zero-downtime blue/green collection alias swaps.

## Files
| File | Purpose |
|---|---|
| `vectordb_lab/store.py` | `VectorPoint`, `VectorCollection` (exact + binary-quantised rescore + payload pre-filter), `VectorCatalog` (blue/green aliases) |
| `vectordb_lab/__main__.py` | Runnable CLI demo (`python3 -m vectordb_lab demo`) |
| `tests/test_vectordb.py` | 5 unit tests (exact vs binary rescore recall, tenant pre-filter, alias swap, dimension mismatch) |

## Run
```bash
cd 04-rag/02-vector-databases/mini-project
python3 -m vectordb_lab demo
python3 -m unittest discover -s tests -v
```

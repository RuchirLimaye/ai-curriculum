# Advanced RAG Patterns & Ablation Lab

**Module:** 04-rag / 04 Advanced RAG Patterns | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `langgraph` in `requirements.txt`)

## Goal
Implement and benchmark advanced RAG patterns against a baseline on a fixed eval set: Parent-Child (small-to-big) expansion, Multi-Query + RRF fusion, bounded Corrective RAG grading/rewriting, query routing (`sql` vs `vector` vs `graph`), and tenant-scoped semantic cache lookup.

## Files
| File | Purpose |
|---|---|
| `advrag_lab/patterns.py` | `parent_child_expand`, `multi_query_rrf`, `corrective_retrieve`, `route_query`, `TenantSemanticCache`, `run_ablation` |
| `advrag_lab/__main__.py` | Runnable CLI demo (`python3 -m advrag_lab demo`) |
| `tests/test_advrag.py` | 6 unit tests (parent-child dedup, multi-query RRF, corrective rewrite & abstain, query router, tenant cache isolation, ablation comparison) |

## Run
```bash
cd 04-rag/04-advanced-rag-patterns/mini-project
python3 -m advrag_lab demo
python3 -m unittest discover -s tests -v
```

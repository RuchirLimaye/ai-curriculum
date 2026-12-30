# RAG Evaluation & CI Regression Gate Mini-Project

**Module:** 04-rag / 03 RAG Evaluation | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `ragas`, `deepeval` in `requirements.txt`)

## Goal
Measure retrieval quality (`Recall@k`, `MRR`, `nDCG@k`), citation precision, and unanswerable refusal accuracy separately, then enforce a deterministic CI regression gate comparing candidate vs. baseline runs.

## Files
| File | Purpose |
|---|---|
| `rageval_lab/metrics.py` | `EvalRecord`, `recall_at_k`, `reciprocal_rank`, `ndcg_at_k`, `citation_precision`, `evaluate_suite`, `ci_regression_gate` |
| `rageval_lab/__main__.py` | Runnable CLI demo (`python3 -m rageval_lab demo`) |
| `tests/test_rageval.py` | 5 unit tests (retrieval metrics, citation precision, refusal accuracy, CI gate pass/fail) |

## Run
```bash
cd 04-rag/03-rag-evaluation/mini-project
python3 -m rageval_lab demo
python3 -m unittest discover -s tests -v
```

# Baseline RAG Mini-Project

**Module:** 04-rag / 01 RAG Pipeline | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `qdrant-client`, `sentence-transformers` in `requirements.txt`)

## Goal
Build the retrieval-and-generation half of RAG in plain Python without external API keys: index chunks with `content_hash` deduplication, pre-filter by `tenant_id` ACL, fuse dense + sparse rankings via Reciprocal Rank Fusion (RRF), short-circuit empty retrieval to `"I don't know"`, verify `[chunk_id]` citations, and measure `Recall@k`.

## Files
| File | Purpose |
|---|---|
| `rag_baseline/pipeline.py` | `hash_embed`, `RAGIndex` (dedup + ACL pre-filter + RRF), `answer_question`, `evaluate_rag` |
| `rag_baseline/__main__.py` | Runnable CLI demo (`python3 -m rag_baseline demo`) |
| `tests/test_rag.py` | 7 unit tests (hybrid RRF, citations, empty retrieval, ACL isolation, dedup, malformed inputs, eval) |

## Run
```bash
cd 04-rag/01-rag-pipeline/mini-project
python3 -m rag_baseline demo
python3 -m unittest discover -s tests -v
```

## How it works

```mermaid
flowchart LR
    C[Chunks + tenant_id] --> DED[Dedup by content_hash]
    DED --> IDX[Vector + Token Index]
    Q[Query + tenant_id] --> ACL[Pre-filter by tenant_id]
    ACL --> DEN[Dense Cosine]
    ACL --> SPR[Sparse Overlap]
    DEN --> RRF[RRF Fusion k=60]
    SPR --> RRF
    RRF -->|empty| IDK["I don't know"]
    RRF -->|top_k| GEN[Generate + verify citations]
```

## Extensions
1. Connect [DMP5](../../../05-data-engineering/05-document-processing/mini-project/README.md) `chunks.jsonl` export directly as input to `RAGIndex.upsert_chunks`.
2. Replace `default_mock_generator` with `LLMClient` from [03-genai-llm/01-llm-apis-and-prompting/mini-project](../../../06-genai-llm/02-llm-apis-and-prompting/mini-project/README.md).
3. Swap `hash_embed` for `sentence-transformers` or Qdrant (`04-rag/vector-databases.md`).

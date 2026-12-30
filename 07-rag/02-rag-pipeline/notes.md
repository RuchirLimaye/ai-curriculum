# 01 - RAG Pipeline: Concepts and Components

> **Prerequisites:** [02-data/05-document-processing](../../05-data-engineering/05-document-processing/notes.md) (DMP5 parsing/chunking/PII), [06-apis-backend/09-capstone](../../09-apis-backend/11-integration-capstone/README.md) (AP9 ingestion API), [03-genai-llm/01-llm-apis-and-prompting](../../06-genai-llm/02-llm-apis-and-prompting/notes.md) (LLM client, token budgeting, delimiters).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Next in 04-rag:** [02-vector-databases](../03-vector-databases/notes.md) → [03-rag-evaluation](../04-rag-evaluation/notes.md) → [04-advanced-rag-patterns](../05-advanced-rag-patterns/notes.md)

## Why RAG
Ground the LLM in private/fresh data, reduce hallucination, provide verifiable citations, enforce tenant/user access control (ACLs), and update knowledge without retraining weights.

## End-to-end lifecycle

```mermaid
flowchart TB
    subgraph Offline[Indexing - offline / DMP5 + AP9]
        A[Documents] --> B[Parse / OCR]
        B --> C[Clean + PII redact + metadata]
        C --> D[Chunk]
        D --> E[Embed]
        E --> F[(Vector index)]
        D --> G[(BM25 / keyword index)]
        D --> H[(Doc store: raw chunks, ACL, version)]
    end
    subgraph Online[Query - online]
        Q[User question + tenant ACL] --> QR[Query rewrite / expand / decompose]
        QR --> R1[Dense retrieval + ACL filter]
        QR --> R2[Sparse BM25 retrieval + ACL filter]
        F --> R1
        G --> R2
        R1 --> FUS[Fusion: RRF]
        R2 --> FUS
        FUS --> RER[Rerank cross-encoder]
        RER --> CTX[Context builder + dedupe + token budget]
        CTX --> LLM[LLM generate + cite]
        LLM --> V[Verify citations / guardrails]
        V --> ANS[Answer + cited sources]
    end
```

### How it connects to completed tracks
1. **DMP5 (`docingest`):** Produces cleaned, PII-redacted chunks with `doc_id`, `chunk_id`, `section_path`, `content_hash`, and `tenant_id`.
2. **AP9 (`06-apis-backend/09-capstone`):** Handles authenticated uploads, outbox/Redis Streams queuing, and stores redacted chunks per tenant.
3. **LLM APIs (`03-genai-llm/llm-apis-and-prompting.md`):** Enforces token budgets, wraps retrieved chunks in untrusted delimiters (`<context>`), and validates structured citations.

---

## Retrieval quality vs. Answer quality
Always measure and debug these **separately**:
- **Retrieval quality** (did we fetch the right chunks?): `Recall@k`, `HitRate@k`, `MRR`, `nDCG@k`. If retrieval misses the gold chunk, the best LLM in the world cannot cite it truthfully.
- **Answer quality** (given the right chunks, did the LLM answer faithfully?): **Faithfulness** (claims supported by context), **Answer Relevance**, **Citation Precision** (cited `chunk_id`s actually support the claim), and **Refusal Accuracy** (says *"I don't know"* when retrieved context is empty or irrelevant).

---

## Components in depth

### 1. Chunking [Must]
| Strategy | When to use | Trade-off |
|---|---|---|
| Fixed size + overlap | Quick baseline (e.g. 400–800 tokens, 10–15% overlap) | Splits mid-sentence or mid-table |
| Recursive character | General prose | Better boundaries; still unaware of headings |
| Structure-aware (headings, sections, tables) | Manuals, policies, wikis | Preserves `section_path` context; needs clean Markdown |
| Parent-child / small-to-big | Dense detail + broad context | Index small chunks for precision, return parent section to LLM |
| Late chunking / contextual retrieval | Ambiguous pronouns ("it", "the policy") | Prepends doc/section summary before embedding (extra indexing cost) |

### 2. Embeddings [Must]
- **Core trade-offs:** Dimension (384 vs 1536/3072) affects RAM/storage and latency; cosine similarity vs dot product (identical if vectors are L2-normalized).
- **Asymmetric prefixes:** Models like E5/BGE expect `"query: ..."` vs `"passage: ..."` prefixes—omitting them silently degrades recall.
- **Versioning:** Changing embedding models invalidates the entire vector space; store `embedding_model` + `chunker_version` in index metadata and re-index into a new collection/alias before switching traffic.
- *External credential note:* Hosted embedding APIs (OpenAI, Cohere) require API keys and send text off-host; open-weights models (`bge-small`, `e5-base`) can run locally.

### 3. Retrieval & Fusion [Must]
- **Dense retrieval:** Captures semantic paraphrases ("cost" ↔ "pricing"), weak on exact SKUs, error codes, and acronyms (`ERR_409`).
- **Sparse retrieval (BM25 / FTS5):** Excels on exact keywords, names, and codes; weak on synonyms.
- **Hybrid + Reciprocal Rank Fusion (RRF):** Combine dense and sparse rankings without fragile score normalization:
  $$\text{RRF}(d) = \sum_{r \in \{\text{dense}, \text{sparse}\}} \frac{1}{k + \text{rank}_r(d)} \quad (k = 60 \text{ default})$$
- **Pre-filtering (ACLs & tenants):** **Always** apply `tenant_id` / ACL filters *inside* the retrieval query (pre-filter), never post-filter after `top_k` (post-filtering leaks existence or returns fewer than `k` results).

### 4. Reranking [Should]
- Retrieve `50–100` candidates cheaply (bi-encoder + BM25), then score `(query, chunk)` pairs jointly with a cross-encoder (e.g. `bge-reranker` or Cohere Rerank—external key required for Cohere) to keep the top `5–10`.

### 5. Generation & Citation [Must]
- Wrap each chunk in explicit delimiters with its ID: `<chunk id="doc1#0">...</chunk>`.
- Instruct the model: *"Answer using ONLY the provided chunks. Cite chunk IDs like `[doc1#0]`. If the chunks do not contain the answer, respond with 'I don't know'."*
- **Empty retrieval short-circuit:** If `len(retrieved) == 0` (or top score is below threshold), return `"I don't know"` immediately without paying for an LLM generation call.

### 6. Index operations [Should]
- Track `content_hash` per document so unchanged docs are skipped on re-ingest, updated docs delete old chunks before inserting new ones, and deleted sources purge stale chunks.

---

## Common failure & debugging scenarios

| Symptom | Likely root cause | Fix |
|---|---|---|
| Answers cite old policy rules | Stale chunks not deleted on doc update | Delete by `doc_id` before upsert; track `version`/`content_hash` |
| Exact error codes (`ECONNREFUSED`) never match | Dense-only retrieval | Add BM25/FTS5 + RRF hybrid search |
| Tenant A sees empty results when Tenant B has top hits | Post-filtering ACLs after `top_k` | Move `tenant_id` filter into pre-filter before `top_k` |
| LLM hallucinates when corpus has no answer | Missing empty-retrieval guard / weak prompt | Short-circuit on empty/low-score retrieval + explicit refusal rule |
| Duplicate chunks crowd out diverse sources | Same doc ingested twice or overlapping chunks | Deduplicate by `content_hash` / `chunk_id` before prompt assembly |

---

## Checklist
- [ ] Baseline RAG in plain Python (<150 lines) with deterministic local/mock embeddings
- [ ] Implement RRF hybrid fusion (dense + sparse) yourself
- [ ] Enforce per-tenant ACL pre-filtering at retrieval time
- [ ] Test empty retrieval, duplicates, malformed inputs, and citation verification
- [ ] Separate retrieval metrics (`Recall@k`) from answer/citation checks

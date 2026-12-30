# 04 - Advanced RAG Patterns: Notes

> **Prerequisites:** [01-rag-pipeline](../02-rag-pipeline/notes.md), [02-vector-databases](../03-vector-databases/notes.md), [03-rag-evaluation](../04-rag-evaluation/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P03 - Production RAG](../../12-projects/P03-production-rag/README.md)

## Contents
1. The golden rule: never add complexity without an ablation
2. Chunk & context patterns (Contextual Retrieval, Parent-Child)
3. Query transformations (Multi-Query, HyDE, Decomposition, Routing)
4. Corrective / Self-RAG & bounded retrieval loops
5. GraphRAG & Text-to-SQL routing
6. Production patterns: semantic cache, freshness & CDC

---

## 1. The golden rule: measure an ablation first [Must]
Every advanced RAG pattern adds **latency, token cost, and failure modes**. Never stack HyDE + multi-query + corrective grading blindly.
Always run a **baseline** ([03-rag-evaluation](../04-rag-evaluation/notes.md)) first, identify the specific failing slice (e.g., short vague queries, missing parent context, numeric aggregations), add **one** technique, and keep it only if the ablation table improves on your golden set!

---

## 2. Chunk & context patterns

| Pattern | How it works | When it helps | Cost / risk |
|---|---|---|---|
| **Parent-child (small-to-big)** | Embed & retrieve small child chunks (`150–250` tok), then swap in their larger parent section (`600–1200` tok) for the LLM | Precise match + full surrounding context | Slightly larger prompt tokens |
| **Contextual retrieval** | Prepend a 1–2 sentence doc/section summary to each chunk *before* embedding & BM25 | Resolves pronouns ("it", "the policy") in isolated chunks | Extra indexing LLM cost (mitigate with prompt caching) |
| **Multi-vector (ColBERT)** | Late-interaction token-level matching | High precision on nuanced phrasing | Much larger index storage |

---

## 3. Query transformations [Should]
- **Multi-query + RRF:** Generate 2–3 phrasings of a user query, retrieve for each, and fuse with Reciprocal Rank Fusion (`k=60`). Boosts recall when user wording differs from doc wording.
- **HyDE (Hypothetical Document Embeddings):** Ask an LLM to draft a hypothetical answer, embed *that* instead of the raw question. Helps for short/vague queries; **hurts** on exact IDs/acronyms or if the LLM hallucinates wrong terminology.
- **Decomposition:** Split multi-hop questions (*"Compare Q1 and Q2 revenue"*) into sub-queries, retrieve separately, then synthesize.
- **Query routing:** Route numeric/aggregate questions (*"How many orders > $500 last month?"*) to **Text-to-SQL** (read-only), prose questions to **vector RAG**, and global corpus summaries to **GraphRAG**.

---

## 4. Corrective / Self-RAG & bounded loops

```mermaid
flowchart TD
    Q[Query] --> RET[Retrieve top-k]
    RET --> GR{Relevance grader}
    GR -->|relevant| GEN[Generate + cite]
    GR -->|poor & retries left| RW[Rewrite query]
    RW --> RET
    GR -->|poor & max_retries hit| ABST[Abstain: "I don't know"]
```

- Grade retrieved chunks *before* generating. If none are relevant, rewrite the query once (bounded `max_rewrites=1..2`); if still poor, abstain rather than hallucinating.

---

## 5. GraphRAG & Text-to-SQL
- **GraphRAG:** Extracts entities/relationships into a knowledge graph + community summaries. Useful for **global** questions (*"What are the top 5 recurring themes across all 10,000 support tickets?"*) where vector top-k only sees 5 snippets. Expensive to build and update; skip for standard Q&A.
- **Text-to-SQL + RAG:** Use vector RAG for unstructured policies/manuals and a **read-only** SQL runner for structured counts, sums, and joins.

---

## 6. Production patterns: semantic cache & freshness
- **Semantic cache:** Cache `(query_embedding, tenant_id) -> answer` in Redis with high similarity threshold (`>= 0.95`) and **strict `tenant_id` scoping** so Tenant A never receives Tenant B's cached answer.
- **Freshness / CDC:** Stream document updates/deletes from source systems via Change Data Capture (or AP9 outbox) and apply time-decay boosts when newer versions exist.

---

## Checklist
- [ ] Run a measured ablation (Baseline vs Parent-Child vs Multi-Query+RRF) on a fixed eval set
- [ ] Implement a bounded Corrective RAG grader (abstains when rewrites fail)
- [ ] Route structured aggregate queries to SQL vs prose queries to RAG
- [ ] Scope semantic caches strictly by `tenant_id`


---

## Context Compression & Long-Context Strategies
- **Context Compression:** Extract only query-relevant sentences/spans (or run a small extractive/abstractive compressor) before feeding chunks to the generator, reducing TTFT and lost-in-the-middle degradation.
- **Long-Context vs. RAG:** Even with 128k–1M token windows, stuffing raw corpora degrades recall on middle tokens and multiplies cost per query; combine metadata/hybrid retrieval with ordered context assembly (highest-relevance chunks at start and end).

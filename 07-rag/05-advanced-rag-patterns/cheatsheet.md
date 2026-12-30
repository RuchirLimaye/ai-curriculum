# 04 - Advanced RAG Patterns: Cheatsheet

## Pick the pattern for the failure mode
| Failure mode in evals | Pattern to test |
|---|---|
| Chunk matches, lacks surrounding context | **Parent-child** (embed small, return parent) |
| Pronouns/ambiguous chunks ("it", "this rule") | **Contextual retrieval** (prepend doc summary) |
| User phrasing doesn't match doc wording | **Multi-query + RRF** or **HyDE** |
| Retrieved chunks are off-topic | **Corrective RAG** grader + bounded rewrite |
| "Count / sum / average across rows" | **Query router -> Read-only Text-to-SQL** |
| "Summarize themes across whole corpus" | **GraphRAG** (global summaries) |

## Safety & cost rules
1. **Ablate before shipping:** Keep a pattern *only* if it beats baseline on your eval set.
2. **Bound rewrites:** `max_rewrites <= 2` in Corrective/Agentic RAG.
3. **Tenant-scope semantic caches:** Always key cache entries by `(tenant_id, query_embedding)`.

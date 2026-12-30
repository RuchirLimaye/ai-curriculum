# 03 - Observability & Cost: Cheatsheet

## RED + LLM metrics
- **RED:** Rate (req/s), Errors (%), Duration (`p50/p95/p99` — never rely on averages alone).
- **LLM:** `TTFT`, `input_tokens`, `output_tokens`, `cost_usd`, `cache_hit_rate`, `fallback_rate`.
- **RAG:** `empty_retrieval_rate`, `top1_score`, `citation_precision`.

## Cost levers (highest ROI first)
1. Cap `max_tokens` & trim retrieved context (`50 -> 5` rerank).
2. Enable prefix + semantic/embedding caching.
3. Route simple queries to small models (`8B` / mini).
4. Enforce per-tenant daily spend caps & agent `max_steps`.

## Alerting rule
- Alert on **SLO burn rate** (user-facing errors/latency/cost), not noisy single-pod CPU spikes.

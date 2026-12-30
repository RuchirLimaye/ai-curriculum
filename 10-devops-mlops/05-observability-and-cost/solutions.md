# 03 - Observability & Cost: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Average vs p95/p99:** A few 10-second timeouts are hidden by thousands of 100ms cached hits in an average, whereas `p95`/`p99` exposes tail-latency pain.
2. **RED vs USE:** **RED** (Rate, Errors, Duration) measures request-facing service health; **USE** (Utilization, Saturation, Errors) measures underlying CPU/GPU/memory/queue saturation.
3. **LLM/RAG signals:** HTTP `200 OK` still happens when RAG retrieves 0 chunks or the LLM hallucinates. Track `empty_retrieval_rate`, `citation_precision`, `tokens`, `cost_usd`, and `fallback_rate`.
4. **Error budget & burn rate:** Error budget = `1 - SLO` allowed failures. Burn-rate alerting pages only when failures consume the budget dangerously fast.
5. **Cost levers:** Rerank/trim context, cap `max_tokens`, cache (prefix + semantic), route simple queries to small models, enforce per-tenant budgets.

## Part B: Coding & Math
1. `1,000,000 * (1 - 0.995) = 5,000` allowed failed requests per month.
2–3. See [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **320 ms avg vs 9s user complaints:** Tail latency (`p95`/`p99`) is degraded—plot `histogram_quantile(0.95, ...)` instead of averages.
2. **Untraceable $650 spike:** Missing `tenant_id`, `trace_id`, `prompt_version`, and `attempts` in structured logs, plus missing per-tenant daily spend caps.

## Part D: Design
- Prometheus + Grafana for RED/GPU metrics; OTel + Langfuse for per-request RAG spans; JSON logs with redacted `tenant_id`/`trace_id`; burn-rate alerts + per-tenant daily budget guard.

## Part E: Quick quiz
1. Rate, Errors, Duration.
2. Langfuse (or Arize Phoenix).
3. `DCGM exporter` (`dcgm-exporter`).
4. No — redact before logging.
5. An incident runbook.

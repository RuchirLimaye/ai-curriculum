# 03 - Observability & Cost: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why is `average` latency misleading compared to `p95` and `p99`?
2. What is the difference between **RED** metrics (services) and **USE** metrics (resources)?
3. Why do standard HTTP metrics miss silent RAG/LLM failures, and what LLM-specific signals close the gap?
4. What is an **error budget**, and why is **burn-rate alerting** better than paging on every single 500 error?
5. Name four concrete levers to cut LLM inference spend by 50%+ without hurting quality.

## Part B: Coding & Math
1. **Error budget math:** An API has a `99.5%` monthly availability SLO over `1,000,000` requests. How many failed requests are allowed in the monthly error budget?
2. Implement `percentile(values, p)` (e.g., `p50`, `p95`, `p99`).
3. Implement `TenantBudgetGuard` that tracks `cost_usd` per `tenant_id` and blocks requests once `daily_limit_usd` is reached.

## Part C: Debug these
1. Your Grafana dashboard shows `avg latency = 320 ms`, yet 10% of users complain the chat takes `9 seconds`. Why didn't the average show it?
2. Daily OpenAI spend jumped from `$40` to `$650` at 3 AM. Your logs have no `trace_id` or `tenant_id`, only total tokens. What observability gap prevented fast root-cause analysis?

## Part D: Design
Design the observability + cost-control stack for a multi-tenant RAG API (SLO: `99.5%` availability, `p95 < 4s`, `< $0.015/query`).

## Part E: Quick quiz
1. What does **RED** stand for?
2. Open-source LLM tracing tool commonly paired with Prometheus/Grafana?
3. GPU metrics exporter for Prometheus?
4. Should raw API keys or customer emails ever appear in structured JSON logs?
5. What document should exist *before* an outage occurs?

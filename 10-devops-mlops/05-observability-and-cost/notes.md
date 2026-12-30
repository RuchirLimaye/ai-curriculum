# 03 - Observability, Monitoring & Cost: Notes

> **Prerequisites:** [01-docker](../02-docker/notes.md), [06-apis-backend/08-reliability-testing](../../09-apis-backend/10-reliability-and-testing/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P09 - MLOps & Observability](../../12-projects/P09-mlops-observability/README.md)

## Contents
1. Three pillars + the LLM trace layer
2. What to measure (RED, USE, LLM, RAG, GPU)
3. OpenTelemetry & LLM observability tools
4. SLOs, error budgets & burn-rate alerting
5. Cost controls & FinOps levers
6. Incident runbooks (write before you need them)

---

## 1. Three pillars + the LLM trace layer [Must]

```mermaid
flowchart LR
    APP[AI Services] -->|metrics| PROM[Prometheus] --> GRAF[Grafana]
    APP -->|JSON logs| LOKI[Loki / ELK] --> GRAF
    APP -->|OTel traces| TEMPO[Tempo / Jaeger] --> GRAF
    APP -->|LLM/RAG spans| LF[Langfuse / Phoenix / LangSmith]
    GPU[DCGM Exporter] --> PROM
    PROM --> AM[Alertmanager] --> ON[PagerDuty / Slack]
```

- **Metrics:** Aggregated time-series counters/histograms (Prometheus) -> cheap, fast alerting.
- **Structured logs:** JSON per event with `trace_id`, `tenant_id`, `prompt_version` (never raw secrets/PII).
- **Distributed traces (OTel):** End-to-end waterfall across `API -> Retriever -> Reranker -> LLM -> DB`.
- **LLM trace layer:** Captures prompt version, retrieved chunk IDs, token counts, TTFT, and judge/thumbs feedback (Langfuse, Arize Phoenix).

---

## 2. What to measure [Must]

| Layer | Key metrics |
|---|---|
| **API (RED)** | **R**ate (req/s), **E**rrors (5xx/429 %), **D**uration (`p50`/`p95`/`p99` latency) |
| **Infra (USE)** | **U**tilization, **S**aturation (queue depth), **E**rrors |
| **LLM** | `input_tokens`, `output_tokens`, `TTFT`, `cost_usd`, cache hit rate, retries, fallback rate |
| **Retrieval** | Retrieval latency, top-1 score, **empty-retrieval rate**, ACL filter drops |
| **Quality** | Citation validity rate, refusal rate, sampled LLM-judge score, user thumbs |
| **GPU** | Utilization %, VRAM/KV-cache %, temperature (`DCGM`) |

---

## 3. SLOs & burn-rate alerting [Should]
- Define **SLOs** rather than alerting on every CPU spike:
  - Availability: `99.5%` non-5xx responses
  - Latency: `p95 TTFT < 1.5s`, `p95 E2E < 6.0s`
  - Quality & Cost: `citation_precision > 0.95`, `cost/query < $0.02`
- **Burn-rate alerting:** Page on-call when the **error budget** is burning fast (e.g., 10× normal error rate over 5m + 1h), not on a single transient blip.

---

## 4. Cost controls & FinOps levers [Must]
1. **Prompt & context trimming:** Rerank `50 -> 5` chunks and cap `max_tokens`.
2. **Caching:** Prompt prefix caching + tenant-scoped exact/semantic cache + embedding cache.
3. **Model routing / cascade:** Small model first; escalate only when needed.
4. **Hard budgets:** Per-tenant daily/monthly spend caps (`429` / degraded mode when exceeded) and `max_steps` on agents.

---

## 5. Incident runbooks [Must]
Write 1-page runbooks before launch for:
- **LLM provider outage:** Verify automatic fallback to secondary provider/model; check error rates.
- **Runaway agent / cost spike:** Trigger kill switch or tighten `max_steps` / per-tenant rate limit.
- **Vector DB degradation:** Check `ef_search`/CPU/RAM; degrade gracefully to BM25-only or cached responses.
- **Prompt-injection incident:** Rotate affected credentials if any, inspect audit logs by `trace_id`, add regression test.

---

## Checklist
- [ ] Instrument RED metrics (`rate`, `error %`, `p50/p95/p99`) and LLM token/cost telemetry
- [ ] Propagate `trace_id` across API, retrieval, and LLM spans
- [ ] Enforce per-tenant daily cost budgets and SLO burn alerts
- [ ] Write incident runbooks for provider outage, cost spike, and prompt injection

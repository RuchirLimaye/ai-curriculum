# RED Metrics, SLO Burn & Cost Budget Mini-Project

**Module:** 07-devops-mlops / 03 Observability & Cost | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `prometheus-client`, `opentelemetry-sdk` in `requirements.txt`)

## Goal
Track RED metrics (`rate`, `error_rate`, `p50`/`p95`/`p99`), LLM cost & empty-retrieval signals, SLO burn-rate alerts, and per-tenant daily spend caps in pure Python.

## Files
| File | Purpose |
|---|---|
| `obs_lab/telemetry.py` | `RequestSpan`, `TelemetryCollector` (`red_summary`, `slo_burn_alert`, `TenantBudgetGuard`) |
| `obs_lab/__main__.py` | Runnable CLI demo (`python3 -m obs_lab demo`) |
| `tests/test_obs.py` | 4 unit tests (RED percentiles, SLO burn alert, tenant budget cap, empty retrieval tracking) |

## Run
```bash
cd 07-devops-mlops/03-observability-and-cost/mini-project
python3 -m obs_lab demo
python3 -m unittest discover -s tests -v
```

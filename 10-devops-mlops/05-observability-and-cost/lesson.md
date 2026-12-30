# Quest 05: Observability, Drift & Cost Budgets 📡

> **Chapter:** DevOps, Cloud, MLOps & GPU Infrastructure · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `10-devops-mlops/02-docker`, `09-apis-backend/10-reliability-and-testing`  
> **Sources:** `_sources/_converted/learnings/08_MLOps_and_Deployment.md` (§1, §8–9, §13, Part 2 §2, §6–7)

---

## 1. 🎯 The Hook: Silent Failures Cost More Than Crashes

In traditional software, a bug throws a `500 Internal Server Error` and wakes up the on-call engineer. In production ML and LLM systems, **the API returns `200 OK` while silently degrading**—input distributions shift (data drift), user behavior changes (concept drift), or an unguarded prompt change triples your daily LLM token bill.

Today you'll build a **Population Stability Index (PSI)** drift detector, a **two-sample KS statistic**, **p50/p95/p99 latency & budget** checkers, and an **LLM token cost calculator** from scratch.

---

## 2. 🧸 Toy World: ML Systems vs. Traditional Software

| Dimension | Traditional Software | ML / LLM Systems |
|---|---|---|
| **Logic** | Deterministic code | Learned weights + prompts + data |
| **Versioning** | Code only (Git) | **Code + Data + Weights + Prompt bundle** |
| **Testing** | Unit & integration tests | Statistical validation & eval gates |
| **Failure Mode** | Crash / `500` error | **Silent degradation** (drift, hallucination, cost spike) |
| **Primary Signals** | RED (Rate, Errors, Duration) | RED + **Data Drift, Prediction Drift, Token/GPU Cost** |

---

## 3. ✋ Unplugged: PSI & Token Cost by Hand

1. **PSI Intuition:** Suppose baseline traffic has 50% young users and 50% older users (`[0.50, 0.50]`). Production shifts to `[0.20, 0.80]`:
   - Bin 1: `(0.20 - 0.50) * ln(0.20 / 0.50) = (-0.30) * (-0.916) ≈ 0.275`
   - Bin 2: `(0.80 - 0.50) * ln(0.80 / 0.50) = (+0.30) * (+0.470) ≈ 0.141`
   - Total `PSI ≈ 0.416` (`>= 0.25` → **major shift**, trigger retraining/alert!).
2. **LLM Token Cost:** A RAG call sends `2,000` input tokens (`$0.0015 / 1K`) and generates `500` output tokens (`$0.0060 / 1K`):
   - `Cost = 2.0 * 0.0015 + 0.5 * 0.0060 = $0.003 + $0.003 = $0.006` per request (`$6.00` per 1,000 requests).

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `population_stability_index(expected, actual, bins=10, eps=1e-6)` — quantile-binned PSI drift detector.
- `ks_statistic(expected, actual)` — two-sample Kolmogorov-Smirnov statistic $D = \sup_x |F_1(x) - F_2(x)|$.
- `latency_percentiles(latencies_ms)` — computes `p50`, `p95`, `p99`, and `mean`.
- `check_latency_budget(stage_latencies_ms, total_budget_ms)` — checks whether `Network + Feature Fetch + Inference + Post-processing` fits within the SLA budget.
- `llm_token_cost(input_tokens, output_tokens, input_price_per_1k, output_price_per_1k)` — exact request cost.

---

## 5. 🏭 Real-World Production Stack (Track B)

In production, these primitives power the observability stack:
- **System & API Metrics:** Prometheus scrapes `RED` (Rate, Errors, Duration `p95`/`p99`) and GPU utilization (`DCGM Exporter`), visualized in Grafana with Alertmanager burn-rate alerts.
- **LLM & RAG Tracing:** OpenTelemetry spans + Langfuse / Arize Phoenix log `prompt_version`, `model_id`, retrieved chunk IDs, TTFT (Time to First Token), and token counts.
- **Safe Rollout & Rollback:** Before switching 100% traffic, **shadow deployments** mirror live requests to the new model silently, while **canary rollouts** (e.g., 5% → 25% → 100%) auto-rollback if `p99` latency or error rate breaches the SLO budget.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Mean Latency Illusion:** 99 requests take `20 ms`, 1 request takes `2,000 ms`. Mean is `39.8 ms` (looks fine!), but `p99` is `2,000 ms`—users experience 2-second stalls.
2. **Unbounded Context Window:** Double the retrieved RAG chunks from 4 to 16 without a token budget. Accuracy barely moves, while input token cost and TTFT spike 4×.
3. **Training-Serving Skew Without Drift Alerts:** Training normalizes features with `mean=50, std=10`, serving passes raw values `mean=500`. Zero exceptions are thrown, but `PSI > 0.25` catches the shift immediately.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Population Stability Index (PSI):**
  $$\text{PSI} = \sum_{i=1}^{B} (q_i - p_i) \ln\left(\frac{q_i}{p_i}\right)$$
  where $p_i$ is the baseline (expected) bin proportion and $q_i$ is the production (actual) bin proportion. Rules of thumb: `< 0.10` no shift, `0.10–0.25` moderate shift, `>= 0.25` major shift.
- **Two-Sample Kolmogorov-Smirnov (KS) Statistic:**
  $$D_{n,m} = \sup_{x} \left| F_{1,n}(x) - F_{2,m}(x) \right|$$
  where $F_{1,n}$ and $F_{2,m}$ are the empirical CDFs of baseline and production samples.
- **Latency Budget Allocation:**
  $$T_{\text{total}} = T_{\text{network}} + T_{\text{feature\_fetch}} + T_{\text{inference}} + T_{\text{post}} \le T_{\text{SLA}}$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why checking *average* latency isn't enough using a pizza delivery analogy.
2. **Interview version:** *"How do you detect silent ML degradation in production when ground-truth labels arrive weeks late, and how do PSI and KS differ?"*

---

## 9. 🏆 Boss Fight

See [mini-project/README.md](mini-project/README.md) and [tests/test_quest.py](tests/test_quest.py) — wire the drift detector (`PSI` & `KS`), latency budget checker, and LLM token cost guard into a single automated health-gate check.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).

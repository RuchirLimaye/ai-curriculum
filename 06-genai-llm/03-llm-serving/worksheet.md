# 02 - LLM Serving: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Explain **TTFT** vs **TPOT**, and which phase (prefill vs decode) is compute-bound vs memory-bandwidth-bound.
2. Why does **static batching** waste GPU capacity for variable-length LLM responses, and how does **continuous batching** fix it?
3. What problem does **PagedAttention** solve compared to contiguous KV-cache allocation?
4. When does **Automatic Prefix Caching (APC)** give the biggest TTFT speedup?
5. Why can a single `32k`-token prompt cause TPOT spikes for other users, and how does **chunked prefill** help?
6. Why must you re-run your golden eval set after quantising a model from FP16 to INT4?
7. What happens if an LLM gateway has no queue admission limit and receives 5× normal traffic?
8. Why should you propagate HTTP client cancellation (`disconnect`) down to the inference worker?

## Part B: Coding & Math
1. **VRAM math:** Estimate weight memory (in GB) for a `14B` parameter model in FP16 (`2 B/param`) vs INT4 (`0.5 B/param`). Can the FP16 version fit on a single `24 GB` GPU?
2. **Latency math:** A request has `TTFT = 250 ms` and `TPOT = 20 ms/token`. What is the total E2E latency for `101` output tokens?
3. Implement `estimate_vram_gb(params_b, bytes_per_param, kv_gb=2.0, overhead_ratio=0.15)`.
4. Implement `compute_e2e_latency_ms(ttft_ms, tpot_ms, output_tokens)`.
5. Implement a bounded `AdmissionQueue` that rejects requests when `active + queued >= max_pending` and routes between a `"small"` and `"large"` backend based on complexity/confidence.

## Part C: Debug these
1. Your vLLM pod restarts in Kubernetes and takes 12 minutes to become ready because it re-downloads `15 GB` of weights from Hugging Face every time. What is missing?
2. Your chat UI feels sluggish (`TTFT = 4.5s`) even though `TPOT = 15 ms`. Inspection shows a 3,000-token system prompt + 10 few-shot examples sent identically on every turn. Which vLLM feature fixes this?
3. Users cancel long generations in the browser, yet GPU utilization stays at 100% for another 30 seconds. What is broken?
4. After quantising a `3B` classifier to `INT4`, JSON formatting breaks on 12% of inputs. What should you do?

## Part D: Design
Design a self-hosted + fallback serving architecture for an internal coding assistant (500 engineers, peak 40 concurrent streams, strict `< 600 ms` TTFT SLO):
- GPU selection & quantisation choice
- Gateway routing (small vs large + hosted fallback)
- Admission control, cancellation, and Prometheus metrics

## Part E: Quick quiz
1. Which metric measures time to the first streamed token?
2. Which vLLM mechanism splits KV cache into fixed-size blocks?
3. Which quantisation format is standard for `llama.cpp` / Ollama?
4. Is LLM decode mostly compute-bound or memory-bandwidth-bound?
5. What HTTP status should an overloaded gateway return with `Retry-After`?

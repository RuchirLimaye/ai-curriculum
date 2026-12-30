# 02 - LLM Serving: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **TTFT vs TPOT:** TTFT is queue + prefill latency (prefill processes all prompt tokens in parallel -> **compute-bound**). TPOT is per-token decode latency (reads full weights + KV cache per token -> **memory-bandwidth-bound**).
2. **Static vs continuous batching:** Static batching forces short responses to wait until the longest sequence in the batch finishes. Continuous batching swaps finished sequences out and new requests in at every decode step.
3. **PagedAttention:** Allocates KV cache in small fixed-size pages on demand rather than reserving a contiguous `max_model_len` buffer upfront, eliminating internal fragmentation.
4. **Prefix caching (APC):** Biggest win when many requests share a long common prefix (system prompt, few-shot examples, shared RAG context).
5. **Chunked prefill:** A `32k` prompt saturates compute for hundreds of milliseconds if prefilled in one shot; chunking it lets decode steps interleave cleanly so TPOT stays smooth.
6. **Quantisation evals:** 4-bit quantisation can degrade reasoning, rare entities, or strict JSON formatting—especially on smaller models (`<= 3B`).
7. **Unbounded queues:** Queue wait balloons past client timeouts, causing retry storms and wasted compute on already-abandoned requests.
8. **Cancellation propagation:** Stops the GPU from generating hundreds of tokens for a client that already disconnected.

## Part B: Coding & Math
1. **VRAM:** `14B * 2 B = 28 GB` (FP16 — does **not** fit on a 24 GB GPU); `14B * 0.5 B = 7 GB` (INT4 — fits comfortably with KV cache).
2. **E2E latency:** `250 + (101 - 1) * 20 = 250 + 2000 = 2,250 ms` (`2.25 s`).
3–5. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **12-min cold start:** Mount a persistent volume (`PVC`) / host cache for model weights (or pre-bake into a node-local cache) instead of downloading on every pod start.
2. **High TTFT with shared prompt:** Enable **Automatic Prefix Caching** (`--enable-prefix-caching`) and keep the static prefix identical at the start of the prompt.
3. **Wasted GPU after disconnect:** Propagate client disconnect / `asyncio.CancelledError` to abort the upstream inference stream.
4. **3B INT4 JSON breakage:** Try FP8/INT8 or a slightly larger model (`7B–8B` INT4), or use constrained decoding / structured repair.

## Part D: Design
- **Model & GPU:** `7B–8B` model in FP8/INT4 on an L4/A10G (`24 GB`) for fast autocomplete, plus a `32B–70B` model (or hosted API) for complex multi-file edits.
- **Gateway:** LiteLLM / custom router with cascade (small first, escalate on low confidence), max queue depth, `429 + Retry-After` load shedding, and hosted fallback.
- **Observability:** Export `ttft_ms`, `tpot_ms`, `queue_depth`, `kv_cache_usage`, and `cost_usd` to Prometheus/Grafana.

## Part E: Quick quiz
1. `TTFT` (Time To First Token).
2. `PagedAttention`.
3. `GGUF`.
4. Memory-bandwidth-bound.
5. `429 Too Many Requests` (or `503 Service Unavailable`).

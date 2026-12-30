# 02 - LLM Serving & Inference Optimisation: Notes

> **Prerequisites:** [01-llm-apis-and-prompting](../02-llm-apis-and-prompting/notes.md), [06-apis-backend](../../09-apis-backend/README.md) (async concurrency, timeouts, SSE streaming), [07-devops-mlops/01-docker](../../10-devops-mlops/02-docker/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P06 - Fine-tune and serve an LLM](../../12-projects/P06-finetune-and-serve-llm/README.md)

## Contents
1. Hosted APIs vs. self-hosting
2. Key serving metrics (TTFT, TPOT, throughput)
3. GPU memory & KV-cache sizing math
4. How vLLM works: PagedAttention & continuous batching
5. Prefix caching, chunked prefill & speculative decoding
6. Quantisation for inference (FP16, FP8, AWQ, GPTQ, GGUF)
7. Model gateways, routing & cascades (LiteLLM)
8. Service boundaries: concurrency, timeouts, cancellation & streaming
9. GPU containers & Kubernetes caveats

---

## 1. Hosted APIs vs. self-hosting

| Option | When to use | Trade-offs |
|---|---|---|
| **Hosted API** (OpenAI, Anthropic, Gemini) | Default starting point; zero GPU ops | Per-token cost at scale; data leaves VPC (unless ZDR/private link) |
| **Ollama / llama.cpp** | Local dev, laptop, edge, CPU/Apple Silicon | Simple GGUF format; not built for high-concurrency multi-user prod |
| **vLLM** [Must] | Production self-hosting on NVIDIA/AMD GPUs | PagedAttention, continuous batching, OpenAI-compatible API, prefix caching, LoRA multi-adapter |
| **SGLang / TGI** | High-throughput structured JSON / RadixAttention | SGLang excels at shared-prefix agents and constrained decoding |
| **TensorRT-LLM / Triton / NIM** | Maximum NVIDIA hardware throughput | Harder build/ops; worth it at very large scale |
| **Cloud managed** (Bedrock, Vertex, Azure AI) | Enterprise compliance + managed scaling | Higher markup than raw GPUs; less control over engine flags |

---

## 2. Key serving metrics [Must]
- **TTFT (Time To First Token):** Time from request arrival to first streamed token. Driven by **queue wait + prefill** (processing the input prompt). Critical for interactive chat UX (`< 500 ms` target).
- **TPOT / ITL (Time Per Output Token / Inter-Token Latency):** Time between consecutive generated tokens during **decode**. Driven by **GPU memory bandwidth** (reading weights + KV cache for every token).
- **E2E Latency:** $\text{TTFT} + (\text{output\_tokens} - 1) \times \text{TPOT}$.
- **Throughput (tokens/sec):** Total generated tokens per second across all concurrent users.
- **Goodput:** Requests/sec meeting *both* TTFT and TPOT SLOs (not raw max throughput under overload).

---

## 3. GPU memory & KV-cache sizing math [Must]
Every inference GPU must hold:
$$\text{VRAM}_{\text{total}} \approx \text{Weights} + \text{KV Cache} + \text{CUDA/Activation Overhead}$$

1. **Weights:** $\text{Params} \times \text{bytes/param}$
   - `7B` in FP16 (`2 B`): `~14 GB`
   - `7B` in INT4/AWQ (`0.5 B`): `~3.5–4.5 GB`
   - `70B` in FP16: `~140 GB` (needs multi-GPU tensor parallelism); in INT4: `~35–40 GB`
2. **KV Cache:** Stores past attention keys & values for every active sequence so decode doesn't recompute the prompt. Grows linearly with `batch_size × seq_len × layers × kv_heads × head_dim × 2 × bytes`.
   - With **GQA (Grouped-Query Attention)** (e.g., Llama-3 8B), KV cache is 4–8× smaller than classic Multi-Head Attention.
3. **Rule of thumb:** Leave `15–20%` VRAM headroom for CUDA graphs, activations, and fragmentation.

---

## 4. How vLLM works: PagedAttention & continuous batching
- **Static batching problem:** If request A finishes in 20 tokens and request B needs 500 tokens, A sits idle waiting for B—wasting GPU compute.
- **Continuous (iteration-level) batching:** At every decode step, finished sequences leave the batch and new waiting requests enter immediately.
- **PagedAttention:** Splits each sequence's KV cache into fixed-size **blocks/pages** (like OS virtual memory) instead of reserving one giant contiguous buffer per `max_model_len`. Eliminates ~60–80% memory waste and unlocks higher concurrency.

---

## 5. Prefix caching, chunked prefill & speculative decoding
- **Automatic Prefix Caching (APC):** System prompts, few-shot examples, and shared RAG instructions are hashed by KV block; repeated prefixes reuse cached KV blocks, cutting TTFT dramatically.
- **Chunked prefill:** Splits huge prompts (e.g., 16k tokens) into smaller chunks interleaved with ongoing decode steps so one long prompt doesn't stall everyone else's TPOT.
- **Speculative decoding:** A tiny fast draft model proposes $k$ tokens; the large target model verifies all $k$ in a single forward pass—lossless speedup when acceptance rate is high.

---

## 6. Quantisation for inference [Should]
- **FP8 (H100/Ada):** Near-zero quality loss, ~2× memory reduction and faster tensor cores.
- **AWQ / GPTQ (INT4 weights, FP16 activations):** ~3.5× smaller weights; great for memory-bound small-batch decode.
- **GGUF (Q4_K_M, Q5_K_M):** CPU/Apple Silicon friendly (`llama.cpp` / Ollama).
- **Rule:** Always run your own golden eval set after quantising—tiny models (`<=3B`) degrade faster under 4-bit quantisation than `>=8B` models.

---

## 7. Model gateways, routing & cascades

```mermaid
flowchart LR
    C[Clients] --> GW[LLM Gateway / Router<br/>auth, budgets, rate limits]
    GW -->|simple / short| S[Small model<br/>vLLM 8B]
    GW -->|complex / low confidence| L[Large model<br/>vLLM 70B]
    GW -->|overload / outage| H[Hosted API fallback]
    S --> M[(Metrics: TTFT, TPOT, $/1M)]
    L --> M
```

- **Model cascade:** Route easy queries to a small/cheap model first; escalate to the large model only when confidence is low or schema validation fails.
- **LiteLLM Proxy:** Unified OpenAI-compatible gateway with per-key spend caps, fallbacks, and Prometheus metrics.

---

## 8. Service boundaries: concurrency, timeouts, cancellation & streaming
- **Admission control (`max_num_seqs` / semaphore):** Reject or shed load (`429`/`503` + `Retry-After`) when the queue exceeds your TTFT SLO rather than letting latencies spiral to 60s.
- **Cancellation propagation:** When the HTTP client disconnects mid-stream, cancel the upstream inference request so the GPU stops generating wasted tokens.
- **Timeouts:** Separate **connect/TTFT timeout** from **total stream timeout**.

---

## 9. GPU containers & Kubernetes caveats
- Requires NVIDIA host driver + **NVIDIA Container Toolkit** (`docker run --gpus all`), `nvidia.com/gpu: 1` resource limits in Kubernetes, and a persistent volume (`PVC`) for Hugging Face weights so pod restarts don't re-download 15–140 GB.
- *Hardware caveat:* Live vLLM/CUDA benchmarks require an NVIDIA GPU and cannot be executed in this CPU-only environment; the lab in [mini-project/](mini-project/README.md) models sizing, continuous-batching queues, and cascade routing deterministically in pure Python.

---

## Checklist
- [ ] Calculate VRAM for weights + KV cache + headroom before choosing a GPU SKU
- [ ] Explain TTFT vs TPOT, continuous batching, and PagedAttention
- [ ] Implement bounded concurrency, queue admission control, and model cascade routing
- [ ] Run vLLM in Docker (`--gpus all`) and benchmark with `vllm bench` / Locust when GPU is available

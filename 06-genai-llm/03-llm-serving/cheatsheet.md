# 02 - LLM Serving: Cheatsheet

## Latency & throughput metrics
- **TTFT:** Queue wait + prefill time (compute-bound). Target `< 500 ms` for chat.
- **TPOT / ITL:** Time per output token during decode (memory-bandwidth-bound).
- **E2E:** `TTFT + (output_tokens - 1) * TPOT`.
- **Goodput:** Throughput that meets *both* TTFT and TPOT SLOs.

## Quick VRAM rule of thumb
- `VRAM ≈ (params_B * bytes_per_param) + KV_cache + 15–20% overhead`
- `7B` FP16 ≈ `14 GB` weights; `7B` INT4 ≈ `4 GB` weights; `70B` INT4 ≈ `35–40 GB` weights.

## vLLM core features
- **PagedAttention:** Non-contiguous KV-cache blocks -> eliminates memory fragmentation.
- **Continuous batching:** New requests join at every decode step -> high GPU utilization.
- **Prefix caching:** Reuses KV blocks for shared system/RAG prompts -> lower TTFT.
- **Chunked prefill:** Prevents huge prompts from spiking decode TPOT.

## Quantisation cheat-table
| Format | Target | Notes |
|---|---|---|
| `FP8` | H100 / Ada GPUs | Minimal accuracy loss, fast |
| `AWQ` / `GPTQ` (INT4) | vLLM GPU | ~3.5× smaller weights |
| `GGUF` (`Q4_K_M`) | `llama.cpp` / Ollama | CPU & Apple Silicon |

## Production safeguards
- Bound queue depth / concurrency (`429` + `Retry-After` on overload).
- Propagate client disconnect/cancellation to stop wasted GPU decode.
- Mount model weights on a persistent volume (`PVC`), never bake 40 GB into an app image.

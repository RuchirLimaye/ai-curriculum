# LLM Serving & Gateway Router Mini-Project

**Module:** 03-genai-llm / 02 LLM Serving | **Needs:** Python 3.12+ (CPU-only, zero external packages required; optional `pytest` in `requirements.txt`)

## Goal
Model and test the key service boundaries of LLM serving without requiring a GPU: VRAM + KV-cache capacity sizing, TTFT/TPOT/E2E latency accounting, bounded queue admission control (`429` load shedding), cascade routing (small -> large -> hosted fallback), and client cancellation propagation.

## Files
| File | Purpose |
|---|---|
| `serving_lab/router.py` | `estimate_vram_gb`, `ServingGateway` (admission limit, cascade routing, cancellation check, TTFT/TPOT metrics) |
| `serving_lab/__main__.py` | Runnable CLI demo (`python3 -m serving_lab demo`) |
| `tests/test_serving.py` | 6 unit tests (VRAM sizing, latency math, admission shedding, cascade routing, fallback, cancellation) |

## Run
```bash
cd 03-genai-llm/02-llm-serving/mini-project
python3 -m serving_lab demo
python3 -m unittest discover -s tests -v
```

## Hardware caveat
Live `vLLM` / CUDA throughput benchmarks require an NVIDIA GPU and are not executed here.

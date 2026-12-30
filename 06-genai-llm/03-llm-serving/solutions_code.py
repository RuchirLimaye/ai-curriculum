"""Runnable reference solutions for 03-genai-llm / 02-llm-serving worksheet."""
from __future__ import annotations


def estimate_vram_gb(
    params_b: float,
    bytes_per_param: float,
    *,
    kv_gb: float = 2.0,
    overhead_ratio: float = 0.15,
) -> float:
    base = params_b * bytes_per_param + kv_gb
    return base * (1.0 + overhead_ratio)


def compute_e2e_latency_ms(ttft_ms: float, tpot_ms: float, output_tokens: int) -> float:
    if output_tokens <= 0:
        return ttft_ms
    return ttft_ms + (output_tokens - 1) * tpot_ms


def select_backend(complexity_score: float, *, primary_healthy: bool = True) -> str:
    if not primary_healthy:
        return "hosted-fallback"
    return "large-70b" if complexity_score >= 0.7 else "small-8b"


if __name__ == "__main__":
    assert estimate_vram_gb(14.0, 2.0) > 24.0
    assert estimate_vram_gb(14.0, 0.5) < 24.0
    assert compute_e2e_latency_ms(250.0, 20.0, 101) == 2250.0
    assert select_backend(0.3) == "small-8b"
    assert select_backend(0.8) == "large-70b"
    assert select_backend(0.3, primary_healthy=False) == "hosted-fallback"
    print("02-llm-serving solutions_code.py: all assertions passed.")

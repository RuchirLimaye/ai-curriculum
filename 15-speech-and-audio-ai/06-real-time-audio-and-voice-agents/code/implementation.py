def voice_turn_latency_ms(vad_ms: float, asr_ms: float, llm_ttft_ms: float, tts_first_ms: float) -> float:
    vals = [vad_ms, asr_ms, llm_ttft_ms, tts_first_ms]
    if any(v < 0 for v in vals):
        raise ValueError("Latencies must be non-negative")
    return sum(vals)

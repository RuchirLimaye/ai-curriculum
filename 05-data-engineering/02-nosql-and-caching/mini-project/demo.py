"""Demo with a fake LLM and a toy embedder (no network, no API key).

python demo.py                       # in-memory backend
REDIS_URL=redis://localhost:6379/0 python demo.py   # real Redis backend
"""
from __future__ import annotations

import hashlib
import math
import os
import re
import time

from llmcache import CachedLLM, MemoryBackend, RateLimitExceeded, RedisBackend, SemanticCache, TokenBucketLimiter


def toy_embed(text: str, dim: int = 256) -> list[float]:
    """Hashed bag of words: good enough to show semantic matching; use a real embedding model in practice."""
    vec = [0.0] * dim
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        vec[int(hashlib.md5(tok.encode()).hexdigest(), 16) % dim] += 1.0
    n = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / n for v in vec]


def fake_llm(model: str, messages: list[dict], params: dict) -> str:
    time.sleep(0.3)                                     # pretend the model is slow
    return f"[{model}] answer to: {messages[-1]['content']}"


def main() -> None:
    if url := os.environ.get("REDIS_URL"):
        import redis
        backend = RedisBackend(redis.Redis.from_url(url))
    else:
        backend = MemoryBackend()
    llm = CachedLLM(fake_llm, backend, model="demo-model", prompt_version="p1",
                    semantic=SemanticCache(toy_embed, threshold=0.75),
                    limiter=TokenBucketLimiter(capacity=5, rate=1))
    questions = [
        "What is the refund policy?",
        "What is the refund policy?",            # exact hit
        "what is the   refund policy",           # case differs -> exact miss, semantic hit
        "Refund policy: what is it?",            # semantic hit
        "How long does shipping take?",
        "How long does shipping take?",
    ]
    for q in questions:
        t0 = time.perf_counter()
        try:
            ans = llm.complete("acme", [{"role": "user", "content": q}], {"temperature": 0})
        except RateLimitExceeded as e:
            ans = f"429: {e}"
        print(f"{(time.perf_counter() - t0) * 1000:7.1f} ms  {q!r:40} -> {ans}")
    s = llm.stats
    print(f"\nexact={s.exact_hits} semantic={s.semantic_hits} misses={s.misses} llm_calls={s.llm_calls} hit_rate={s.hit_rate:.0%}")


if __name__ == "__main__":
    main()

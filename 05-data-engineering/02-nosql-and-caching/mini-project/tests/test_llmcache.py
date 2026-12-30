from __future__ import annotations

import threading
import time

import fakeredis
import pytest

from demo import toy_embed
from llmcache import (
    CachedLLM,
    MemoryBackend,
    RateLimitExceeded,
    RedisBackend,
    RedisSlidingWindowLimiter,
    SemanticCache,
    TokenBucketLimiter,
    canonical_key,
)


class FakeClock:
    def __init__(self, t: float = 1000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


class CountingLLM:
    def __init__(self, delay: float = 0.0) -> None:
        self.calls = 0
        self.delay = delay
        self._lock = threading.Lock()

    def __call__(self, model, messages, params):
        with self._lock:
            self.calls += 1
        time.sleep(self.delay)
        return f"answer:{messages[-1]['content']}"


def user(q: str) -> list[dict[str, str]]:
    return [{"role": "user", "content": q}]


# ---------- keys ----------
def test_canonical_key_is_order_and_whitespace_insensitive():
    a = canonical_key("llm", "v1", model="m", messages=user("hi   there"), params={"a": 1, "b": 2})
    b = canonical_key("llm", "v1", params={"b": 2, "a": 1}, messages=user("hi there\n"), model="m")
    c = canonical_key("llm", "v2", model="m", messages=user("hi there"), params={"a": 1, "b": 2})
    assert a == b and a != c and a.startswith("llm:v1:")


# ---------- backends ----------
def test_memory_backend_ttl_and_lru():
    clock = FakeClock()
    m = MemoryBackend(max_entries=2, clock=clock)
    m.set("a", "1", ttl_s=10)
    m.set("b", "2", ttl_s=10)
    assert m.get("a") == "1"            # a becomes most recently used
    m.set("c", "3", ttl_s=10)           # evicts b (least recently used)
    assert m.get("b") is None and m.get("a") == "1" and m.get("c") == "3"
    clock.t += 11
    assert m.get("a") is None and len(m) == 1


def test_redis_backend_roundtrip_and_ttl():
    r = fakeredis.FakeRedis()
    be = RedisBackend(r)
    be.set("k", "v", ttl_s=5)
    assert be.get("k") == "v" and 0 < r.pttl("k") <= 5000
    be.delete("k")
    assert be.get("k") is None


def test_redis_backend_degrades_to_miss_when_down():
    class Broken:
        def get(self, *a, **k): raise ConnectionError("down")
        def set(self, *a, **k): raise ConnectionError("down")
        def delete(self, *a, **k): raise ConnectionError("down")

    be = RedisBackend(Broken())
    llm_fn = CountingLLM()
    llm = CachedLLM(llm_fn, be, model="m", prompt_version="p1")
    assert llm.complete("t", user("q")) == "answer:q"           # request still succeeds
    assert be.errors == 2 and llm_fn.calls == 1


# ---------- exact cache ----------
@pytest.mark.parametrize("backend_factory", [MemoryBackend, lambda: RedisBackend(fakeredis.FakeRedis())])
def test_exact_cache_hits_and_scoping(backend_factory):
    llm_fn = CountingLLM()
    llm = CachedLLM(llm_fn, backend_factory(), model="m", prompt_version="p1")
    llm.complete("acme", user("What is X?"))
    llm.complete("acme", user("What  is X?"))                  # whitespace-normalised -> hit
    llm.complete("other", user("What is X?"))                  # different tenant -> miss
    llm.complete("acme", user("What is X?"), {"temperature": 0.7})   # non-deterministic -> never cached
    llm.complete("acme", user("What is X?"), {"temperature": 0.7})
    assert llm_fn.calls == 4 and llm.stats.exact_hits == 1


def test_prompt_version_change_invalidates():
    backend = MemoryBackend()
    fn = CountingLLM()
    CachedLLM(fn, backend, model="m", prompt_version="p1").complete("t", user("q"))
    CachedLLM(fn, backend, model="m", prompt_version="p2").complete("t", user("q"))
    assert fn.calls == 2


# ---------- semantic cache ----------
def test_semantic_cache_threshold_and_scope():
    sc = SemanticCache(toy_embed, threshold=0.75)   # toy embedder: 4 of 5 shared words -> cosine 0.8
    sc.add("acme", "What is the refund policy?", "30 days")
    assert sc.lookup("acme", "refund policy: what is it")[0] == "30 days"
    assert sc.lookup("acme", "How long does shipping take?")[0] is None
    assert sc.lookup("other", "What is the refund policy?")[0] is None     # tenant isolation


def test_semantic_hits_only_for_single_turn_deterministic_requests():
    fn = CountingLLM()
    llm = CachedLLM(fn, MemoryBackend(), model="m", prompt_version="p1", semantic=SemanticCache(toy_embed, 0.75))
    llm.complete("t", user("What is the refund policy?"))
    assert llm.complete("t", user("refund policy - what is it?")) == "answer:What is the refund policy?"
    multi = [{"role": "user", "content": "I bought a laptop"}, {"role": "user", "content": "What is the refund policy?"}]
    llm.complete("t", multi)                                    # history changes meaning -> no semantic reuse
    assert llm.stats.semantic_hits == 1 and fn.calls == 2


# ---------- single flight ----------
def test_concurrent_identical_requests_call_llm_once():
    fn = CountingLLM(delay=0.2)
    llm = CachedLLM(fn, MemoryBackend(), model="m", prompt_version="p1")
    barrier = threading.Barrier(10)
    out: list[str] = []

    def worker():
        barrier.wait()
        out.append(llm.complete("t", user("hot question")))

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert fn.calls == 1 and out == ["answer:hot question"] * 10


# ---------- rate limiting ----------
def test_token_bucket_burst_refill_and_retry_after():
    clock = FakeClock()
    tb = TokenBucketLimiter(capacity=3, rate=0.5, clock=clock)
    for _ in range(3):
        tb.acquire("u")
    with pytest.raises(RateLimitExceeded) as e:
        tb.acquire("u")
    assert e.value.retry_after_s == pytest.approx(2.0)
    clock.t += 2.0
    tb.acquire("u")                                             # one token refilled
    tb.acquire("v")                                             # independent key


def test_redis_sliding_window_limiter_shared_state():
    r = fakeredis.FakeRedis()
    clock = FakeClock(100.0)
    a = RedisSlidingWindowLimiter(r, limit=2, window_s=10, clock=clock)
    b = RedisSlidingWindowLimiter(r, limit=2, window_s=10, clock=clock)   # second "process", same Redis
    a.acquire("tenant1")
    clock.t += 1
    b.acquire("tenant1")
    with pytest.raises(RateLimitExceeded) as e:
        a.acquire("tenant1")
    assert e.value.retry_after_s == pytest.approx(9.0)
    clock.t += 9.01
    b.acquire("tenant1")                                        # first event slid out of the window


def test_rate_limit_applies_only_on_cache_miss():
    fn = CountingLLM()
    clock = FakeClock()
    llm = CachedLLM(fn, MemoryBackend(), model="m", prompt_version="p1",
                    limiter=TokenBucketLimiter(capacity=1, rate=0.01, clock=clock))
    llm.complete("t", user("a"))
    for _ in range(5):
        llm.complete("t", user("a"))                            # cache hits do not consume tokens
    with pytest.raises(RateLimitExceeded):
        llm.complete("t", user("b"))
    assert llm.stats.hit_rate == pytest.approx(5 / 7)

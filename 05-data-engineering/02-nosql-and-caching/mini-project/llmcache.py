"""llmcache: exact + semantic caching and rate limiting for LLM calls, with in-memory and Redis backends."""
from __future__ import annotations

import hashlib
import json
import math
import threading
import time
from collections import OrderedDict
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

Clock = Callable[[], float]
Embedder = Callable[[str], Sequence[float]]


# ---------------------------------------------------------------- keys
def canonical_key(namespace: str, version: str, **parts: Any) -> str:
    """Deterministic key: same inputs (any dict order, extra whitespace in messages) -> same key."""
    def norm(v: Any) -> Any:
        if isinstance(v, str):
            return " ".join(v.split())
        if isinstance(v, dict):
            return {k: norm(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [norm(x) for x in v]
        return v
    payload = json.dumps(norm(parts), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return f"{namespace}:{version}:{hashlib.sha256(payload.encode()).hexdigest()}"


# ---------------------------------------------------------------- backends
class CacheBackend(Protocol):
    def get(self, key: str) -> str | None: ...
    def set(self, key: str, value: str, ttl_s: float) -> None: ...
    def delete(self, key: str) -> None: ...


class MemoryBackend:
    """Thread-safe in-process LRU cache with per-entry TTL."""

    def __init__(self, max_entries: int = 10_000, clock: Clock = time.monotonic) -> None:
        self._data: OrderedDict[str, tuple[float, str]] = OrderedDict()
        self._max, self._clock = max_entries, clock
        self._lock = threading.Lock()

    def get(self, key: str) -> str | None:
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return None
            expires, value = item
            if expires <= self._clock():
                del self._data[key]
                return None
            self._data.move_to_end(key)
            return value

    def set(self, key: str, value: str, ttl_s: float) -> None:
        with self._lock:
            self._data[key] = (self._clock() + ttl_s, value)
            self._data.move_to_end(key)
            while len(self._data) > self._max:
                self._data.popitem(last=False)          # evict least recently used

    def delete(self, key: str) -> None:
        with self._lock:
            self._data.pop(key, None)

    def __len__(self) -> int:
        return len(self._data)


class RedisBackend:
    """Redis-backed cache; failures degrade to cache misses instead of breaking requests."""

    def __init__(self, client: Any) -> None:
        self.r = client
        self.errors = 0

    def get(self, key: str) -> str | None:
        try:
            v = self.r.get(key)
        except Exception:                               # redis.RedisError or connection issues
            self.errors += 1
            return None
        return v.decode() if isinstance(v, bytes) else v

    def set(self, key: str, value: str, ttl_s: float) -> None:
        try:
            self.r.set(key, value, px=max(1, int(ttl_s * 1000)))
        except Exception:
            self.errors += 1

    def delete(self, key: str) -> None:
        try:
            self.r.delete(key)
        except Exception:
            self.errors += 1


# ---------------------------------------------------------------- semantic cache
def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


@dataclass
class SemanticCache:
    """Brute-force semantic cache scoped per tenant (use a vector index for large sizes)."""

    embed: Embedder
    threshold: float = 0.95
    max_per_scope: int = 1_000
    _entries: dict[str, list[tuple[list[float], str]]] = field(default_factory=dict)

    def lookup(self, scope: str, text: str) -> tuple[str | None, float]:
        q = list(self.embed(text))
        best, best_sim = None, -1.0
        for vec, value in self._entries.get(scope, []):
            sim = cosine(q, vec)
            if sim > best_sim:
                best, best_sim = value, sim
        return (best, best_sim) if best_sim >= self.threshold else (None, best_sim)

    def add(self, scope: str, text: str, value: str) -> None:
        bucket = self._entries.setdefault(scope, [])
        bucket.append((list(self.embed(text)), value))
        del bucket[: max(0, len(bucket) - self.max_per_scope)]


# ---------------------------------------------------------------- rate limiting
class RateLimitExceeded(Exception):
    def __init__(self, retry_after_s: float) -> None:
        super().__init__(f"rate limit exceeded; retry after {retry_after_s:.2f}s")
        self.retry_after_s = retry_after_s


class TokenBucketLimiter:
    """In-process token bucket per key: `capacity` burst, `rate` tokens per second."""

    def __init__(self, capacity: float, rate: float, clock: Clock = time.monotonic) -> None:
        self.capacity, self.rate, self.clock = capacity, rate, clock
        self._state: dict[str, tuple[float, float]] = {}
        self._lock = threading.Lock()

    def acquire(self, key: str, cost: float = 1.0) -> None:
        if cost > self.capacity:
            raise ValueError("cost exceeds bucket capacity")
        with self._lock:
            now = self.clock()
            tokens, ts = self._state.get(key, (self.capacity, now))
            tokens = min(self.capacity, tokens + (now - ts) * self.rate)
            if tokens < cost:
                self._state[key] = (tokens, now)
                raise RateLimitExceeded((cost - tokens) / self.rate)
            self._state[key] = (tokens - cost, now)


class RedisSlidingWindowLimiter:
    """At most `limit` events per `window_s` per key, shared across processes (sorted set of timestamps).

    Check-and-add runs inside WATCH/MULTI so concurrent clients cannot both pass at the limit.
    """

    def __init__(self, client: Any, limit: int, window_s: float, clock: Clock = time.time) -> None:
        self.r, self.limit, self.window, self.clock = client, limit, window_s, clock

    def acquire(self, key: str) -> None:
        import redis

        zkey = f"rl:{key}"
        while True:
            now = self.clock()
            with self.r.pipeline() as pipe:
                try:
                    pipe.watch(zkey)
                    pipe.zremrangebyscore(zkey, "-inf", now - self.window)
                    count = pipe.zcard(zkey)
                    if count >= self.limit:
                        oldest = pipe.zrange(zkey, 0, 0, withscores=True)
                        pipe.unwatch()
                        retry = (oldest[0][1] + self.window - now) if oldest else self.window
                        raise RateLimitExceeded(max(retry, 0.0))
                    pipe.multi()
                    pipe.zadd(zkey, {f"{now:.6f}:{id(pipe)}": now})
                    pipe.expire(zkey, int(math.ceil(self.window)) + 1)
                    pipe.execute()
                    return
                except redis.WatchError:
                    continue                            # another client changed the key: retry


# ---------------------------------------------------------------- the facade
@dataclass
class CacheStats:
    exact_hits: int = 0
    semantic_hits: int = 0
    misses: int = 0
    llm_calls: int = 0

    @property
    def hit_rate(self) -> float:
        total = self.exact_hits + self.semantic_hits + self.misses
        return (self.exact_hits + self.semantic_hits) / total if total else 0.0


LLMFn = Callable[[str, list[dict[str, str]], dict[str, Any]], str]


class CachedLLM:
    """Wraps an LLM function with exact cache, optional semantic cache, single-flight and rate limiting."""

    def __init__(self, llm: LLMFn, backend: CacheBackend, *, model: str, prompt_version: str,
                 ttl_s: float = 3600, semantic: SemanticCache | None = None,
                 limiter: TokenBucketLimiter | RedisSlidingWindowLimiter | None = None) -> None:
        self.llm, self.backend, self.model, self.prompt_version = llm, backend, model, prompt_version
        self.ttl_s, self.semantic, self.limiter = ttl_s, semantic, limiter
        self.stats = CacheStats()
        self._inflight: dict[str, threading.Event] = {}
        self._lock = threading.Lock()

    def key(self, tenant: str, messages: list[dict[str, str]], params: dict[str, Any]) -> str:
        return canonical_key("llm", "v1", tenant=tenant, model=self.model, pv=self.prompt_version,
                             messages=messages, params=params)

    def complete(self, tenant: str, messages: list[dict[str, str]], params: dict[str, Any] | None = None) -> str:
        params = params or {}
        cacheable = params.get("temperature", 0) == 0          # only deterministic requests are reused
        key = self.key(tenant, messages, params)
        question = messages[-1]["content"]

        if cacheable:
            if (hit := self.backend.get(key)) is not None:
                self.stats.exact_hits += 1
                return hit
            if self.semantic and len(messages) == 1:            # single-turn only: context changes meaning
                value, _ = self.semantic.lookup(f"{tenant}:{self.model}:{self.prompt_version}", question)
                if value is not None:
                    self.stats.semantic_hits += 1
                    return value

        with self._lock:                                        # single-flight: one caller computes per key
            event = self._inflight.get(key)
            leader = event is None
            if leader:
                event = self._inflight[key] = threading.Event()
        if not leader:
            event.wait()
            if cacheable and (hit := self.backend.get(key)) is not None:
                self.stats.exact_hits += 1
                return hit
        try:
            self.stats.misses += 1
            if self.limiter:
                self.limiter.acquire(tenant)
            self.stats.llm_calls += 1
            answer = self.llm(self.model, messages, params)
            if cacheable:
                self.backend.set(key, answer, self.ttl_s)
                if self.semantic and len(messages) == 1:
                    self.semantic.add(f"{tenant}:{self.model}:{self.prompt_version}", question, answer)
            return answer
        finally:
            if leader:
                event.set()
                with self._lock:
                    self._inflight.pop(key, None)

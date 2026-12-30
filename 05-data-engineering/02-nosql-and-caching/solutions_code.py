"""Reference solutions for worksheet 02-data/02 (Parts B and C), run against fakeredis.

pip install fakeredis redis && python solutions_code.py
To use a real server: REDIS_URL=redis://localhost:6379/15 python solutions_code.py   (uses db 15, flushes it)
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import threading
import time
from collections.abc import Callable
from typing import Any

import redis

r: redis.Redis
if url := os.environ.get("REDIS_URL"):
    r = redis.Redis.from_url(url, decode_responses=True)
    r.flushdb()
else:
    import fakeredis

    r = fakeredis.FakeRedis(decode_responses=True)

# ---------------- Part B ----------------
# B1 TTL
r.set("greeting", "hello", ex=10)
assert r.get("greeting") == "hello" and 0 < r.ttl("greeting") <= 10

# B2 counters + leaderboard
for page, n in {"home": 5, "docs": 9, "pricing": 3, "blog": 7}.items():
    for _ in range(n):
        r.incr(f"views:{page}")
        r.zincrby("views:leaderboard", 1, page)
assert r.get("views:docs") == "9"
assert r.zrevrange("views:leaderboard", 0, 2, withscores=True) == [("docs", 9.0), ("blog", 7.0), ("home", 5.0)]

# B3 hash
r.hset("user:1", mapping={"name": "Ada", "credits": 10})
r.hincrby("user:1", "credits", 5)
assert r.hgetall("user:1") == {"name": "Ada", "credits": "15"}

# B4 capped list of recent messages
for i in range(8):
    r.rpush("chat:c1", f"msg{i}")
    r.ltrim("chat:c1", -5, -1)
assert r.lrange("chat:c1", 0, -1) == ["msg3", "msg4", "msg5", "msg6", "msg7"]

# B5 idempotency key
assert r.set("idem:payment-123", 1, nx=True, ex=86400) is True
assert r.set("idem:payment-123", 1, nx=True, ex=86400) is None


# B6 fixed window limiter
def fixed_window_allow(user: str, limit: int, window_s: int, now: float) -> bool:
    key = f"rl:fw:{user}:{int(now // window_s)}"
    pipe = r.pipeline()
    pipe.incr(key)
    pipe.expire(key, window_s)
    count, _ = pipe.execute()
    return count <= limit


assert [fixed_window_allow("u1", 3, 10, 100.0) for _ in range(4)] == [True, True, True, False]
assert fixed_window_allow("u1", 3, 10, 110.0)              # next window


# B7 sliding window limiter (sorted set of timestamps)
def sliding_window_allow(user: str, limit: int, window_s: float, now: float) -> bool:
    key = f"rl:sw:{user}"
    pipe = r.pipeline()
    pipe.zremrangebyscore(key, "-inf", now - window_s)
    pipe.zcard(key)
    _, count = pipe.execute()
    if count >= limit:
        return False
    r.zadd(key, {f"{now}-{random.random()}": now})
    r.expire(key, int(window_s) + 1)
    return True


assert [sliding_window_allow("u2", 3, 10, t) for t in (0, 1, 2, 3)] == [True, True, True, False]
assert sliding_window_allow("u2", 3, 10, 10.5)            # the t=0 request has slid out

# B8 MULTI/EXEC transfer
r.set("points:a", 50)
r.set("points:b", 0)
with r.pipeline() as pipe:                                # transactional pipeline = MULTI/EXEC
    pipe.decrby("points:a", 10)
    pipe.incrby("points:b", 10)
    pipe.execute()
assert (r.get("points:a"), r.get("points:b")) == ("40", "10")

# B9 streams with a consumer group
r.xgroup_create("events", "workers", id="0", mkstream=True)
for i in range(3):
    r.xadd("events", {"type": "ingest", "doc": f"d{i}"})
msgs = r.xreadgroup("workers", "w1", {"events": ">"}, count=10)
ids = [mid for _, entries in msgs for mid, _ in entries]
assert len(ids) == 3 and r.xpending("events", "workers")["pending"] == 3
r.xack("events", "workers", *ids)
assert r.xpending("events", "workers")["pending"] == 0

# B10 SCAN
found = sorted(k for k in r.scan_iter(match="views:*", count=100) if k != "views:leaderboard")
assert found == ["views:blog", "views:docs", "views:home", "views:pricing"]


# ---------------- Part C ----------------
# C1 cache-aside with TTL jitter
def cache_aside(key: str, loader: Callable[[], Any], ttl: int) -> tuple[Any, bool]:
    if (raw := r.get(key)) is not None:
        return json.loads(raw), True
    value = loader()
    r.set(key, json.dumps(value), ex=max(1, int(ttl * random.uniform(0.9, 1.1))))
    return value, False


calls = {"n": 0}


def load_profile() -> dict:
    calls["n"] += 1
    return {"id": 7, "plan": "pro"}


assert cache_aside("profile:7", load_profile, 300) == ({"id": 7, "plan": "pro"}, False)
assert cache_aside("profile:7", load_profile, 300) == ({"id": 7, "plan": "pro"}, True)
assert calls["n"] == 1 and 270 <= r.ttl("profile:7") <= 330


# C2 stable LLM cache key
def make_llm_key(model: str, messages: list[dict], params: dict, prompt_version: str) -> str:
    norm = [{"role": m["role"], "content": " ".join(m["content"].split())} for m in messages]
    payload = json.dumps({"model": model, "messages": norm, "params": params, "pv": prompt_version},
                         sort_keys=True, separators=(",", ":"))
    return "llm:v1:" + hashlib.sha256(payload.encode()).hexdigest()


k1 = make_llm_key("m", [{"role": "user", "content": "Hi  there\n"}], {"temperature": 0, "max_tokens": 50}, "p3")
k2 = make_llm_key("m", [{"content": "Hi there", "role": "user"}], {"max_tokens": 50, "temperature": 0}, "p3")
k3 = make_llm_key("m", [{"role": "user", "content": "Hi there"}], {"max_tokens": 50, "temperature": 0}, "p4")
assert k1 == k2 and k1 != k3


# C3 token bucket with injected clock
class TokenBucket:
    def __init__(self, capacity: float, refill_per_sec: float, clock: Callable[[], float] = time.monotonic):
        self.capacity, self.rate, self.clock = capacity, refill_per_sec, clock
        self.tokens, self.ts = capacity, clock()

    def allow(self, cost: float = 1.0) -> bool:
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.ts) * self.rate)
        self.ts = now
        if self.tokens >= cost:
            self.tokens -= cost
            return True
        return False


t = {"now": 0.0}
tb = TokenBucket(capacity=5, refill_per_sec=1, clock=lambda: t["now"])
assert [tb.allow() for _ in range(6)] == [True] * 5 + [False]     # burst of 5, then empty
t["now"] = 2.0
assert [tb.allow() for _ in range(3)] == [True, True, False]       # 2 tokens refilled


# C4 single-flight: concurrent misses for one key call the loader once
class SingleFlight:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._inflight: dict[str, threading.Event] = {}
        self._results: dict[str, Any] = {}

    def do(self, key: str, fn: Callable[[], Any]) -> Any:
        with self._lock:
            event = self._inflight.get(key)
            leader = event is None
            if leader:
                event = self._inflight[key] = threading.Event()
        if leader:
            try:
                self._results[key] = fn()
            finally:
                event.set()
                with self._lock:
                    del self._inflight[key]
            return self._results[key]
        event.wait()
        return self._results[key]


sf = SingleFlight()
loads = {"n": 0}
start = threading.Barrier(20)


def slow_loader() -> str:
    loads["n"] += 1
    time.sleep(0.2)
    return "value"


results: list[str] = []
threads = [threading.Thread(target=lambda: (start.wait(), results.append(sf.do("hot", slow_loader)))) for _ in range(20)]
for th in threads:
    th.start()
for th in threads:
    th.join()
assert loads["n"] == 1 and results == ["value"] * 20


# C5 namespace invalidation by version bump
def ns_key(ns: str, key: str) -> str:
    version = r.get(f"{ns}:version") or "1"
    return f"{ns}:v{version}:{key}"


def bump_version(ns: str) -> int:
    return int(r.incr(f"{ns}:version")) if r.exists(f"{ns}:version") else int(r.set(f"{ns}:version", 2) and 2)


r.set(ns_key("rag:cache", "q1"), "old answer", ex=3600)
assert r.get(ns_key("rag:cache", "q1")) == "old answer"
assert bump_version("rag:cache") == 2
assert r.get(ns_key("rag:cache", "q1")) is None            # old entries are unreachable and expire by TTL
assert bump_version("rag:cache") == 3

print("worksheet 02-data/02 reference solutions: all asserts passed")

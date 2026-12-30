from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass
from typing import Any, Awaitable, Callable


@dataclass
class Bucket:
    tokens: float
    updated_at: float


class TokenBucket:
    def __init__(self, capacity: int, refill_per_second: float, clock: Callable[[], float]):
        if capacity <= 0 or refill_per_second <= 0:
            raise ValueError("capacity and refill rate must be positive")
        self.capacity = float(capacity)
        self.rate = refill_per_second
        self.clock = clock
        self.buckets: dict[str, Bucket] = {}

    def consume(self, key: str, cost: float = 1.0) -> tuple[bool, float]:
        now = self.clock()
        bucket = self.buckets.setdefault(key, Bucket(self.capacity, now))
        bucket.tokens = min(self.capacity, bucket.tokens + max(0.0, now - bucket.updated_at) * self.rate)
        bucket.updated_at = now
        if cost <= 0 or cost > self.capacity:
            raise ValueError("cost must be positive and no greater than capacity")
        if bucket.tokens >= cost:
            bucket.tokens -= cost
            return True, 0.0
        return False, (cost - bucket.tokens) / self.rate


class IdempotencyConflict(Exception):
    pass


class IdempotencyStore:
    def __init__(self):
        self._data: dict[tuple[str, str, str], tuple[str, dict[str, Any]]] = {}

    @staticmethod
    def digest(payload: Any) -> str:
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(raw.encode()).hexdigest()

    def get_or_create(self, tenant: str, operation: str, key: str, payload: Any,
                      create: Callable[[], dict[str, Any]]) -> tuple[dict[str, Any], bool]:
        identity = (tenant, operation, key)
        digest = self.digest(payload)
        existing = self._data.get(identity)
        if existing:
            prior_digest, response = existing
            if prior_digest != digest:
                raise IdempotencyConflict("key was already used with a different request")
            return response, True
        response = create()
        self._data[identity] = (digest, response)
        return response, False


class CircuitOpen(Exception):
    pass


class CircuitBreaker:
    def __init__(self, threshold: int, reset_after: float, clock: Callable[[], float]):
        self.threshold = threshold
        self.reset_after = reset_after
        self.clock = clock
        self.failures = 0
        self.opened_at: float | None = None
        self.probe_in_flight = False

    @property
    def state(self) -> str:
        if self.opened_at is None:
            return "closed"
        if self.clock() - self.opened_at < self.reset_after:
            return "open"
        return "half_open"

    async def call(self, operation: Callable[[], Awaitable[Any]]) -> Any:
        state = self.state
        if state == "open":
            raise CircuitOpen("dependency circuit is open")
        if state == "half_open":
            if self.probe_in_flight:
                raise CircuitOpen("half-open probe already running")
            self.probe_in_flight = True
        try:
            result = await operation()
        except Exception:
            self.failures += 1
            if state == "half_open" or self.failures >= self.threshold:
                self.opened_at = self.clock()
            raise
        else:
            self.failures = 0
            self.opened_at = None
            return result
        finally:
            self.probe_in_flight = False

import asyncio
import pytest
from fastapi.testclient import TestClient
from app import main
from reliability import CircuitBreaker, CircuitOpen, IdempotencyConflict, IdempotencyStore, TokenBucket


class Clock:
    value = 0.0
    def __call__(self):
        return self.value


def test_token_bucket_burst_refill_and_key_isolation():
    clock = Clock()
    limiter = TokenBucket(2, 1, clock)
    assert limiter.consume("tenant-a")[0]
    assert limiter.consume("tenant-a")[0]
    allowed, retry = limiter.consume("tenant-a")
    assert not allowed and retry == 1
    assert limiter.consume("tenant-b")[0]
    clock.value += 1.0
    assert limiter.consume("tenant-a")[0]


def test_idempotency_replays_and_conflicts_on_changed_payload():
    store = IdempotencyStore()
    calls = []
    create = lambda: calls.append(1) or {"job_id": "j1"}
    first, replay = store.get_or_create("t1", "ingest", "k1", {"doc": "a"}, create)
    second, replayed = store.get_or_create("t1", "ingest", "k1", {"doc": "a"}, create)
    assert first == second and not replay and replayed and len(calls) == 1
    with pytest.raises(IdempotencyConflict):
        store.get_or_create("t1", "ingest", "k1", {"doc": "b"}, create)


@pytest.mark.asyncio
async def test_circuit_opens_fails_fast_and_recovers():
    clock = Clock()
    breaker = CircuitBreaker(threshold=2, reset_after=5, clock=clock)
    async def fail():
        raise OSError("upstream")
    with pytest.raises(OSError): await breaker.call(fail)
    with pytest.raises(OSError): await breaker.call(fail)
    assert breaker.state == "open"
    with pytest.raises(CircuitOpen): await breaker.call(fail)
    clock.value += 5
    assert breaker.state == "half_open"
    async def ok(): return "ready"
    assert await breaker.call(ok) == "ready"
    assert breaker.state == "closed"


def test_api_rate_limit_and_idempotent_response(monkeypatch):
    clock = Clock()
    limiter = TokenBucket(3, 1, clock)
    store = IdempotencyStore()
    app = main.create_app(limiter=limiter, idempotency=store)
    with TestClient(app) as client:
        first = client.post("/v1/operations", headers={"X-Tenant": "t1", "Idempotency-Key": "k1"}, json={"value": 3})
        replay = client.post("/v1/operations", headers={"X-Tenant": "t1", "Idempotency-Key": "k1"}, json={"value": 3})
        conflict = client.post("/v1/operations", headers={"X-Tenant": "t1", "Idempotency-Key": "k1"}, json={"value": 4})
        limited = client.post("/v1/operations", headers={"X-Tenant": "t1", "Idempotency-Key": "k2"}, json={"value": 2})
    assert first.status_code == replay.status_code == 200
    assert first.json()["result"] == replay.json()["result"]
    assert replay.json()["replayed"] is True and conflict.status_code == 409
    assert limited.status_code == 429 and "retry-after" in limited.headers

import asyncio
import fakeredis.aioredis
from fastapi.testclient import TestClient
from app.jobs import DEAD_STREAM, STREAM, run_one
from app.main import create_app


def test_api_returns_202_and_pollable_job():
    async def scenario():
        redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
        async with redis:
            with TestClient(create_app(redis)) as client:
                response = client.post("/v1/ingestions", json={"document_id": "doc-123"})
                assert response.status_code == 202
                body = response.json()
                assert body["status"] == "queued"
                status = client.get(body["status_url"])
                assert status.status_code == 200 and status.json()["document_id"] == "doc-123"
                assert "tenant_id" not in status.json()
                assert client.get("/v1/jobs/missing").status_code == 404
    asyncio.run(scenario())


def test_worker_success_acknowledges_and_updates_status():
    async def scenario():
        redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
        async with redis:
            from app.jobs import JobStore
            job = await JobStore(redis).enqueue("doc-ok")
            calls = []
            async def process(job_id, document_id):
                calls.append((job_id, document_id))
            assert await run_one(redis, process)
            state = await JobStore(redis).get(job["job_id"])
            assert state["status"] == "succeeded" and state["attempts"] == "1"
            assert calls == [(job["job_id"], "doc-ok")]
    asyncio.run(scenario())


def test_worker_retries_then_succeeds():
    async def scenario():
        redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
        async with redis:
            from app.jobs import JobStore
            job = await JobStore(redis).enqueue("doc-retry")
            calls = 0
            async def process(job_id, document_id):
                nonlocal calls
                calls += 1
                if calls == 1:
                    raise RuntimeError("transient")
            assert await run_one(redis, process)
            assert (await JobStore(redis).get(job["job_id"]))["status"] == "queued"
            assert await run_one(redis, process)
            state = await JobStore(redis).get(job["job_id"])
            assert state["status"] == "succeeded" and state["attempts"] == "2"
    asyncio.run(scenario())


def test_max_attempts_moves_job_to_dead_stream():
    async def scenario():
        redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
        async with redis:
            from app.jobs import JobStore
            job = await JobStore(redis).enqueue("doc-poison")
            async def fail(job_id, document_id):
                raise ValueError("bad input")
            for _ in range(3):
                assert await run_one(redis, fail, max_attempts=3)
            state = await JobStore(redis).get(job["job_id"])
            dead = await redis.xrange(DEAD_STREAM)
            assert state["status"] == "failed" and state["error_code"] == "processing_failed"
            assert len(dead) == 1 and dead[0][1]["reason"] == "max_attempts"
    asyncio.run(scenario())


def test_request_validation_and_no_raw_error_leaks():
    async def scenario():
        redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
        async with redis:
            with TestClient(create_app(redis)) as client:
                assert client.post("/v1/ingestions", json={"document_id": "../secret"}).status_code == 422
                response = client.post("/v1/ingestions", json={"document_id": "doc", "tenant_id": "attacker"})
                assert response.status_code == 422
    asyncio.run(scenario())

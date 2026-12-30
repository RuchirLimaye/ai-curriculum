from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable

from redis.asyncio import Redis

STREAM = "jobs:ingestion"
DEAD_STREAM = "jobs:dead"
GROUP = "ingestion-workers"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class JobStore:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def enqueue(self, document_id: str, tenant_id: str = "tenant-demo") -> dict[str, str]:
        job_id = uuid.uuid4().hex
        fields = {"job_id": job_id, "document_id": document_id, "tenant_id": tenant_id,
                  "status": "queued", "attempts": "0", "created_at": now()}
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.hset(f"job:{job_id}", mapping=fields)
            pipe.xadd(STREAM, {"job_id": job_id, "document_id": document_id, "tenant_id": tenant_id})
            await pipe.execute()
        return fields

    async def get(self, job_id: str) -> dict[str, str] | None:
        value = await self.redis.hgetall(f"job:{job_id}")
        return value or None


async def ensure_group(redis: Redis) -> None:
    try:
        await redis.xgroup_create(STREAM, GROUP, id="0", mkstream=True)
    except Exception as exc:
        if "BUSYGROUP" not in str(exc):
            raise


async def run_one(redis: Redis, process: Callable[[str, str], Awaitable[None]], *,
                  consumer: str = "worker-1", max_attempts: int = 3) -> bool:
    """Consume one delivery; processor must make side effects idempotent by job ID."""
    await ensure_group(redis)
    batches = await redis.xreadgroup(GROUP, consumer, {STREAM: ">"}, count=1, block=1)
    if not batches:
        return False
    stream, messages = batches[0]
    message_id, data = messages[0]
    job_id = data["job_id"]
    job_key = f"job:{job_id}"
    attempts = await redis.hincrby(job_key, "attempts", 1)
    await redis.hset(job_key, mapping={"status": "running", "updated_at": now()})
    try:
        await process(job_id, data["document_id"])
    except Exception:
        if attempts >= max_attempts:
            async with redis.pipeline(transaction=True) as pipe:
                pipe.hset(job_key, mapping={"status": "failed", "error_code": "processing_failed", "updated_at": now()})
                pipe.xadd(DEAD_STREAM, {"job_id": job_id, "reason": "max_attempts", "attempts": str(attempts)})
                pipe.xack(stream, GROUP, message_id)
                await pipe.execute()
        else:
            async with redis.pipeline(transaction=True) as pipe:
                pipe.hset(job_key, mapping={"status": "queued", "updated_at": now()})
                pipe.xadd(stream, {"job_id": job_id, "document_id": data["document_id"],
                                   "tenant_id": data["tenant_id"]})
                pipe.xack(stream, GROUP, message_id)
                await pipe.execute()
        return True
    async with redis.pipeline(transaction=True) as pipe:
        pipe.hset(job_key, mapping={"status": "succeeded", "updated_at": now()})
        pipe.xack(stream, GROUP, message_id)
        await pipe.execute()
    return True

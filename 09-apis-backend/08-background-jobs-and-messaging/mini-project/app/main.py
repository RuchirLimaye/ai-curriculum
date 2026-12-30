from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from redis.asyncio import Redis

from app.jobs import JobStore


class IngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    document_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")


def create_app(redis: Redis) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        # Caller owns Redis connection lifecycle so tests/app composition can share it.

    app = FastAPI(title="AP7 Document Jobs", lifespan=lifespan)
    app.state.jobs = JobStore(redis)

    def get_jobs(request: Request) -> JobStore:
        return request.app.state.jobs

    @app.post("/v1/ingestions", status_code=202)
    async def enqueue(payload: IngestionRequest, jobs: JobStore = Depends(get_jobs)):
        job = await jobs.enqueue(payload.document_id)
        return {"job_id": job["job_id"], "status": job["status"],
                "status_url": f"/v1/jobs/{job['job_id']}"}

    @app.get("/v1/jobs/{job_id}")
    async def status(job_id: str, jobs: JobStore = Depends(get_jobs)):
        job = await jobs.get(job_id)
        if job is None:
            raise HTTPException(404, "Job not found")
        return {key: job[key] for key in ("job_id", "document_id", "status", "attempts", "created_at", "updated_at", "error_code") if key in job}

    return app

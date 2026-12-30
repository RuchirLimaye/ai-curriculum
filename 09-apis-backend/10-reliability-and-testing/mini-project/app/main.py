import time

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel, ConfigDict

from reliability import IdempotencyConflict, IdempotencyStore, TokenBucket


class Operation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: int


def create_app(limiter: TokenBucket | None = None, idempotency: IdempotencyStore | None = None) -> FastAPI:
    app = FastAPI(title="AP8 Reliability Primitives")
    app.state.limiter = limiter or TokenBucket(5, 1, time.monotonic)
    app.state.idempotency = idempotency or IdempotencyStore()

    @app.post("/v1/operations")
    def operate(
        payload: Operation,
        request: Request,
        tenant: str = Header("demo", alias="X-Tenant"),
        key: str = Header(..., alias="Idempotency-Key"),
    ):
        allowed, retry_after = request.app.state.limiter.consume(tenant)
        if not allowed:
            raise HTTPException(429, "Rate limit exceeded", headers={"Retry-After": str(max(1, int(retry_after + 0.999)))} )
        try:
            result, replay = request.app.state.idempotency.get_or_create(
                tenant, "operation", key, payload.model_dump(),
                lambda: {"result": payload.value * 2},
            )
        except IdempotencyConflict as exc:
            raise HTTPException(409, str(exc)) from exc
        return {**result, "replayed": replay}

    return app


app = create_app()

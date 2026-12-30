# 02 - FastAPI: Solutions

## Part A
1. WSGI is the older synchronous Python web-server interface; ASGI supports async, WebSockets and lifespan. Uvicorn is an ASGI server: it accepts sockets, parses HTTP and calls the app.
2. Path identifies a resource (`/items/{id}`); query filters/paginates (`?limit=20`); body carries structured input (JSON model).
3. Clients should not set server-owned ID, tenant, status or timestamps; outputs should not expose internal fields. Separate models prevent mass assignment and data leaks.
4. It validates/filters output, documents it in OpenAPI and prevents accidental serialisation of internal/secret fields.
5. Make fields optional/default `None`, then use `model_dump(exclude_unset=True)` so omitted means unchanged while explicit null can be treated as clear (if permitted).
6. `Depends` constructs/injects shared resources (repo, auth principal, settings); tests override the provider with a fake/in-memory object.
7. Connection pools are expensive resources; creating once reuses connections and ensures orderly cleanup. Per-request clients lose pooling; import-time clients break tests/workers.
8. Liveness asks whether the process is alive (restart if not); readiness asks whether it can serve traffic (do not route yet if startup/dependency setup is incomplete).
9. Sync endpoints run in a threadpool; async endpoints execute on the event loop and must await async I/O.
10. `time.sleep`, sync HTTP/DB calls in async code, large CPU-bound loops, synchronous file parsing: all block the event loop.
11. It runs in the same process after response; process restart loses work, no durable state/retry/visibility. Use a queue + worker.
12. Each worker is a separate process with separate memory; there is no shared dict, and restarts lose it. Use DB/Redis.
13. `UploadFile` streams/spools to disk; `bytes` reads the whole upload into memory, risking OOM.
14. Work that takes too long for a request: document ingestion, batch inference, large exports; return 202 and a job resource.
15. `HTTPException` is an HTTP-specific edge response; a domain exception describes business failure independent of transport, then a handler maps it to HTTP.

## Part B
Project reference implementation is in `mini-project/app/`; `pytest` tests success, validation, pagination, request IDs, errors and dependency isolation.

## Part C
1. `requests.get` is blocking; use `httpx.AsyncClient` with `await`, or define a sync endpoint.
2. Define a response DTO that omits `password_hash` and set `response_model`; never return raw ORM objects.
3. Mutable defaults can be shared or rejected; use `Field(default_factory=list)`.
4. Use `with TestClient(app)` (enters lifespan) or an async lifespan-aware client.
5. In-memory state differs per worker and resets on restart; use shared Postgres/Redis.
6. Define a PATCH model with optional fields and `exclude_unset=True`; only apply fields supplied.
7. Return 404 with the stable error schema, not 200.
8. Move work into lifespan or a dependency/route; imports must be cheap and side-effect-free.

## Part D
Suggested layout: `app/main.py` factory/composition; `api/routes/{chat,documents,jobs,search}.py`; `schemas.py`; `services/{rag,ingestion}.py`; `repositories/{documents,jobs}.py`; `deps.py` for DB session, Redis, user. `/chat` async SSE, `/documents` upload -> 202 queue, `/jobs/{id}` poll, `/search` async or sync based on store client. Auth dependency derives tenant from token; every repository/search call receives the authenticated tenant and applies it in SQL/vector filtering (never client-provided tenant).

## Part E
1. 422.
2. `model_dump(exclude_unset=True)`.
3. `/openapi.json`.
4. No.
5. `httpx.AsyncClient` or move the sync call to a threadpool.

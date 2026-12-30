# 02 - FastAPI Foundations: Notes

Goal: build a typed, documented and tested REST API in FastAPI, and understand the lifecycle, dependency injection, validation, errors, routing, middleware, startup/shutdown and deployment considerations. This module's mini-project is a small in-memory document catalogue; later modules add async, auth, database and jobs.

## Contents
1. ASGI and FastAPI mental model
2. Project layout and application factory
3. Routes, path/query/body parameters
4. Pydantic request and response models
5. Validation and response filtering
6. Errors and Problem Details
7. Dependency injection
8. Routers and API versioning
9. Middleware, request IDs and logging
10. Lifespan, resources and health probes
11. Testing with TestClient/httpx
12. OpenAPI, Swagger and client generation
13. Sync vs async endpoints
14. Running with Uvicorn/Gunicorn
15. Common mistakes

---

## 1. ASGI and FastAPI mental model

FastAPI is an ASGI application (Starlette web layer + Pydantic validation). Uvicorn is an ASGI server that accepts network connections and invokes the app. A route receives a parsed request, validates it, calls application logic, then serialises a response.

```mermaid
sequenceDiagram
    participant C as Client
    participant U as Uvicorn (ASGI server)
    participant M as Middleware
    participant R as Router
    participant V as Pydantic validation
    participant S as Service / repository
    C->>U: HTTP request
    U->>M: ASGI scope + receive/send
    M->>R: route match
    R->>V: parse path/query/body into model
    V-->>R: typed input or 422
    R->>S: call business logic
    S-->>R: result or domain exception
    R->>M: response model serialisation
    M-->>U: status + headers + body
    U-->>C: HTTP response
```

**ASGI** supports async request handling, WebSockets and lifespan events (startup/shutdown). Unlike WSGI, it can keep many connections alive while waiting on I/O.

## 2. Project layout and application factory

```text
app/
  __init__.py
  main.py             # app factory / composition root
  api/
    __init__.py
    deps.py           # dependencies
    routes/
      documents.py
  schemas.py           # public request/response models
  services.py          # business rules
  repository.py        # storage interface/implementation
  errors.py
  config.py
  logging_config.py
tests/
  conftest.py
  test_documents.py
```

Keep route handlers thin: HTTP-specific validation/status codes at the edge; business rules in services; storage behind a repository. Use `create_app(settings, repository)` so tests can inject fake dependencies and each app has isolated state. Avoid import-time side effects (opening DB connections, network calls).

## 3. Routes and parameter sources

```python
from fastapi import FastAPI, Path, Query, Header, Cookie, Body
app = FastAPI()

@app.get("/v1/documents/{doc_id}")
def get_document(
    doc_id: str = Path(min_length=1, max_length=80),
    include: str | None = Query(None, description="Optional representation expansion"),
    x_request_id: str | None = Header(None),
): ...

@app.post("/v1/search")
def search(payload: SearchRequest = Body(...)): ...
```
- Simple scalar types in a route -> path; other scalars -> query. Pydantic model -> JSON body. `Header`, `Cookie`, `Body`, `File`, `Form` override the default.
- Path parameters are always required. Query parameters may have defaults, bounds (`ge`, `le`), regex/pattern and description.
- Multiple body models can be wrapped in a single request model; avoid ambiguous implicit body parsing.
- File uploads use `UploadFile` (streamed/spooled) rather than `bytes` (loads whole file in memory).

## 4. Pydantic request and response models

```python
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

class DocumentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=300)
    source_uri: HttpUrl
    doc_type: str = Field(default="note", pattern=r"^(note|policy|manual)$")
    metadata: dict[str, str] = Field(default_factory=dict)

    @field_validator("title")
    @classmethod
    def strip_title(cls, value: str) -> str:
        return value.strip()

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    status: str
    created_at: datetime
```
- Use distinct **input** and **output** models: do not let callers set server-owned IDs, tenant IDs, status or timestamps (mass-assignment risk).
- `response_model=DocumentOut` filters internal fields from output and validates your response.
- Defaults for mutable values: `Field(default_factory=list/dict)`.
- Pydantic coerces by default; use `StrictInt`, `StrictStr` or strict config if coercion would be dangerous.
- `extra="forbid"` rejects misspelled/unknown fields instead of silently ignoring them.
- Models provide JSON Schema/OpenAPI automatically. For PATCH, use optional fields plus `model_dump(exclude_unset=True)` to distinguish omitted from explicit null.

## 5. Validation and response filtering

```python
@app.post("/v1/documents", status_code=201, response_model=DocumentOut)
def create_document(payload: DocumentCreate, repo=Depends(get_repo)):
    return repo.create(payload)
```
FastAPI/Pydantic returns 422 for invalid request bodies/parameters. Customize the handler only if you preserve useful field-level errors and a stable contract. `response_model` prevents accidentally returning ORM internals or secrets. Validate file size/type and business invariants too; schema validation cannot tell whether a URI belongs to the authenticated tenant.

## 6. Errors and Problem Details

Raise `HTTPException` for HTTP boundary errors:
```python
from fastapi import HTTPException
raise HTTPException(status_code=404, detail={"code": "not_found", "resource": "document"})
```
For larger apps, define domain exceptions (`DocumentMissing`, `Conflict`) and map them in exception handlers to a consistent RFC 9457-style body. Include a request id; do not expose stack traces/DB errors. Log the traceback server-side. Don't use `HTTPException` deep in domain logic (couples service code to HTTP).

## 7. Dependency injection

```python
from typing import Annotated
from fastapi import Depends, Header, HTTPException

def get_repo() -> DocumentRepository: ...
def get_current_user(authorization: Annotated[str | None, Header()] = None) -> User:
    if not authorization: raise HTTPException(401, "missing credentials")
    ...

RepoDep = Annotated[DocumentRepository, Depends(get_repo)]
UserDep = Annotated[User, Depends(get_current_user)]

@router.get("/{doc_id}", response_model=DocumentOut)
def read_doc(doc_id: str, repo: RepoDep, user: UserDep):
    return repo.get_for_tenant(doc_id, user.tenant_id)
```
- Dependencies can be sync or async, nested, cached once per request (default), and yield a resource with cleanup (`yield` for DB sessions).
- Use them for auth, DB sessions, config, rate limiters, HTTP clients.
- Override dependencies in tests: `app.dependency_overrides[get_repo] = lambda: fake_repo`.
- Security scopes: `OAuth2PasswordBearer`, `Security(..., scopes=[...])` (module 05).

## 8. Routers and API versioning

```python
from fastapi import APIRouter, FastAPI
router = APIRouter(prefix="/documents", tags=["documents"])
@router.get("/{doc_id}") ...
app.include_router(router, prefix="/v1")
```
Split routers by resource/domain; use tags and descriptions. Version in path (`/v1`) is explicit and easy to route. Keep v1 backward-compatible; add v2 only for breaking changes.

## 9. Middleware, request IDs and logging

Middleware wraps every request/response. Good for CORS, correlation/request ID, timing, security headers, metrics. Order matters (outermost runs first and last).
```python
from uuid import uuid4
from starlette.middleware.base import BaseHTTPMiddleware

@app.middleware("http")
async def request_context(request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response
```
Use structured logs with method/path/status/duration/request_id; avoid query strings with secrets and avoid logging full document bodies. CORS config should use explicit origins in production.

## 10. Lifespan, resources and health probes

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=10)
    app.state.model = load_model()
    yield
    await app.state.http.aclose()

app = FastAPI(lifespan=lifespan)
```
- Create shared pools/clients once at startup, close at shutdown; never create a new DB or HTTP client per request.
- `/healthz`: process is alive (liveness; should not depend on every upstream).
- `/readyz`: instance can serve (DB/config loaded, warm model). Return 503 until ready.
- Avoid slow heavyweight model loading in module import; use lifespan and a startup probe.

## 11. Testing with TestClient/httpx

```python
from fastapi.testclient import TestClient

def test_create():
    with TestClient(app) as client:          # enters lifespan
        r = client.post("/v1/documents", json={"title": "Policy", "source_uri": "https://x.test/a.pdf"})
    assert r.status_code == 201
```
Test success, validation, all error codes, response schemas, auth/tenant isolation, pagination edges, middleware/request IDs, lifespan cleanup. Override dependencies with fakes. Use `httpx.AsyncClient(transport=ASGITransport(app=app))` for async tests. Do not call real LLMs/DBs in unit tests; use fake transports/in-memory repos. Integration tests can use Testcontainers/Docker; load tests are separate.

## 12. OpenAPI, Swagger and clients

FastAPI exposes `/openapi.json`, `/docs` (Swagger UI) and `/redoc`. Set `title`, `version`, `description`, tags; add examples and response models. Export schema in CI and diff for breaking changes. Generate clients via `openapi-generator`, `datamodel-code-generator` or `orval`. Don't assume auto-generated schemas are perfect: review error responses, auth, streaming and file upload semantics.

## 13. Sync vs async endpoints

- `def` endpoints run in Starlette's threadpool; use for blocking libraries (sync SQLAlchemy, boto3) and short work.
- `async def` runs on event loop; only use async I/O libraries (`httpx.AsyncClient`, asyncpg, redis.asyncio). `time.sleep`, `requests.get` or heavy CPU blocks the loop.
- Do not use async just for style. For CPU-bound parsing/model inference use worker/process/GPU service, not the event loop.
- FastAPI `BackgroundTasks` run after response in same process; not durable, not for long CPU jobs. Use queue/worker (module 07).

## 14. Running with Uvicorn/Gunicorn

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000  # dev only
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4 # production container (one worker/container often preferred)
```
- `--reload` only for dev. Workers are separate processes: in-memory state is not shared and lifespan runs per worker.
- Configure proxy headers only behind trusted proxies; SSE needs proxy buffering disabled and long read timeouts.
- Graceful shutdown: stop accepting, finish in-flight requests, close resources. Container health/readiness endpoints matter.
- Deployment, Docker, reverse proxy and Kubernetes are in track 07.

## 15. Common mistakes

| Mistake | Fix |
|---|---|
| `async def` calls `requests.get` | use `httpx.AsyncClient` or a sync `def` endpoint |
| Return a DB ORM object with hidden fields | explicit `response_model` DTO |
| Mutable default `tags=[]` | Pydantic `Field(default_factory=list)` |
| Trust tenant_id in request | derive from authenticated principal, filter every query |
| Store all files in `bytes` | `UploadFile`, stream, size limits |
| Use `BackgroundTasks` for durable work | queue + worker |
| App fails on import in tests | app factory, inject dependencies, no import side effects |
| One giant route file | APIRouter per resource, service/repository layers |
| Return 200 for every error | correct 4xx/5xx and stable error body |
| TestClient skips startup | use `with TestClient(app)` |

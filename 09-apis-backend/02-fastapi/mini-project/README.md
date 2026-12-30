# AP2 - FastAPI Document Catalogue

**Module:** 06 APIs / 02 FastAPI foundations | **Needs:** Python 3.10+, FastAPI, Pydantic v2, httpx, pytest

## Goal
Build a typed CRUD REST API with validation, response DTOs, cursor pagination, a repository dependency, consistent Problem Details errors, request IDs, lifespan readiness and tests. The in-memory repository is intentionally a test/dev adapter; AP6 replaces it with a database.

## Files
| File | Purpose |
|---|---|
| `app/models.py` | Input/output models, domain exceptions, repository Protocol and thread-safe in-memory repository |
| `app/main.py` | `create_app`, routes, DI by constructor closure, middleware, exception handlers, health/readiness |
| `tests/test_api.py` | 10 endpoint contract tests using `TestClient` and isolated repositories |

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload --port 8000
```
Then visit `http://127.0.0.1:8000/docs`; examples:
```bash
curl -i -X POST http://127.0.0.1:8000/v1/documents \
  -H 'Content-Type: application/json' \
  -d '{"title":"Refund policy","source_uri":"https://files.test/refund.pdf"}'
curl http://127.0.0.1:8000/v1/documents?limit=20
curl http://127.0.0.1:8000/healthz
```

## Routes
| Method | Path | Success | Behaviour |
|---|---|---:|---|
| GET | `/healthz` | 200 | liveness |
| GET | `/readyz` | 200/503 | ready after lifespan startup |
| POST | `/v1/documents` | 201 | create; duplicate source -> 409 |
| GET | `/v1/documents` | 200 | filter by status, cursor pagination, max limit 100 |
| GET | `/v1/documents/{id}` | 200/404 | read one |
| PATCH | `/v1/documents/{id}` | 200/404/422 | update only explicitly supplied fields |
| DELETE | `/v1/documents/{id}` | 204/404 | delete; second delete -> 404 (documented policy) |

## How it works
- `DocumentCreate` is the input DTO (`extra="forbid"`); callers cannot set IDs, status or timestamps. `DocumentOut` is the response DTO.
- `create_app(repository)` is the composition point. Tests pass a fresh `MemoryDocumentRepository` per client, proving isolated state. A `DocumentRepository` Protocol defines the adapter seam for AP6's SQLAlchemy repository.
- Domain exceptions `MissingDocument` and `DuplicateSource` are mapped centrally to `application/problem+json`; Pydantic validation errors are mapped to a stable 422 body with field/code/message. Unexpected errors remain server errors and should be logged, not exposed.
- Middleware accepts or generates `X-Request-ID`, stores it on the request, and returns it in the response. A production logger would include the same ID.
- Lifespan marks the app ready at startup and not ready at shutdown; `TestClient` is used as a context manager so lifespan runs.
- Cursor is a base64 encoding of the last ID in this toy; production should use a stable `(created_at,id)` key and sign/validate the cursor.

## Tasks
1. Add sorting by created time and a signed keyset cursor; test insert-between-pages behaviour.
2. Add a request-size and metadata-size limit.
3. Add configurable CORS settings (exact origins; do not allow wildcard with credentials).
4. Add a `Problem` handler for unexpected exceptions with a generic 500 response and request id; assert no traceback leaks.
5. Add an `Idempotency-Key` to create with persisted request hash/response (AP8 covers design; AP6 gives persistent DB).
6. Add OpenAPI examples and a schema snapshot test.

## Acceptance checklist
- [ ] 10 tests pass
- [ ] `/docs` and `/openapi.json` work
- [ ] You can explain request validation, response filtering, DI, lifespan and the sync endpoint model
- [ ] Tenant/auth is not implemented yet; document why AP5 must add it before production

## Troubleshooting
| Problem | Fix |
|---|---|
| `422` on `source_uri` | must be a valid absolute URL |
| state disappears on restart | expected: in-memory adapter; AP6 adds persistence |
| state differs with workers | each process has its own memory; use DB/Redis |
| readiness is false in tests | use `with TestClient(app)` to enter lifespan |

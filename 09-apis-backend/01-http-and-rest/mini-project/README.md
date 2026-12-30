# AP1 - Design a REST API Contract

**Module:** 06 APIs / 01 HTTP and REST | **Needs:** Python 3.10+, `fastapi httpx pydantic pyyaml pytest`

## Goal
Design an API before implementing it. You will inspect a contract-first OpenAPI spec, build a small working item API, test method/status/schema/pagination behaviour, and practise reviewing a breaking change. This bridges HTTP knowledge to FastAPI (AP2).

## Files
| File | Purpose |
|---|---|
| `openapi.yaml` | Document ingestion/jobs/search contract: paths, schemas, auth, responses, errors |
| `tests/test_contract.py` | Validates key contract structure and exercises a tiny FastAPI resource API |
| `requirements.txt` | Test dependencies |

## Run
```bash
cd mini-project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
```
The tests use `TestClient`; no server/network is started. Explore the implemented mini API:
```python
from test_contract import client
r = client.post("/v1/items", json={"name": "Parser", "tags": ["pdf"]})
print(r.status_code, r.json())                  # 201, {id, name, tags}
print(client.get("/v1/items?limit=1").json())
```

## How it works
- `openapi.yaml` is **contract-first**: it defines the API a client can rely on, before implementation. Inspect `paths`, operation IDs, request/response schemas, auth scheme and reusable Problem Details errors.
- The example FastAPI app is deliberately small: `POST /v1/items` validates input with Pydantic and returns 201, `GET /v1/items` is cursor-paginated, and `GET /v1/items/{id}` returns 404 if absent.
- `Query(ge=1, le=100)` enforces a page-size bound. A real cursor should be opaque and signed; this toy uses an offset string to keep the example readable.
- Tests use `TestClient`, so they send in-process ASGI requests. They assert observable HTTP behaviour, not internal function calls.
- FastAPI's `/openapi.json` is generated from code. The separate YAML is the desired client contract; in a real project, compare/diff the generated schema against the reviewed contract in CI.

## Tasks
1. Add `PATCH /v1/items/{id}` with optional `name` and `tags`; test partial update and 404.
2. Add a `Problem` response example for 422 and make validation errors consistent across routes.
3. Replace offset-style cursor with a stable `(created_at,id)` keyset cursor; add a test with an insertion between page requests.
4. Add `ETag` to GET; support `If-None-Match` -> 304.
5. Add an idempotency key to create and test repeat requests.
6. Add OpenAPI validation using `openapi-spec-validator`; try intentionally breaking a `$ref` and fix it.
7. Draw request lifecycle: browser -> DNS/TLS -> gateway -> FastAPI -> database.

## Acceptance checklist
- [ ] `pytest` passes
- [ ] Explain 200 vs 201 vs 202 and 401 vs 403
- [ ] Explain safe vs idempotent methods and when to retry
- [ ] API contract documents success and failure responses, bounds and auth
- [ ] Pagination bounds are enforced server-side

## Troubleshooting
| Problem | Fix |
|---|---|
| `ModuleNotFoundError: yaml` | Activate venv and install `pyyaml` |
| TestClient errors after dependency changes | Use compatible FastAPI/httpx versions from the course venv |
| `openapi.yaml` reference error | Check spelling and `#/components/...` paths |

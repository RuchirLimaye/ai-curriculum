# 02 - FastAPI: Worksheet

## Part A: Concepts
1. ASGI vs WSGI; what does Uvicorn do?
2. Difference between a path parameter, query parameter and body model.
3. Why separate input and output Pydantic models?
4. Why use `response_model`?
5. How do you handle optional fields on PATCH and distinguish omitted from null?
6. What is dependency injection in FastAPI? How is it useful in tests?
7. Why should shared HTTP/DB clients be created in lifespan?
8. `/healthz` vs `/readyz`.
9. Sync `def` vs `async def`: how does FastAPI run each?
10. What operations block an event loop?
11. Why is `BackgroundTasks` not a durable queue?
12. Why does an in-memory repository fail with multiple Uvicorn workers?
13. When would you use `UploadFile` rather than `bytes`?
14. Which operations should return 202?
15. What is the difference between HTTPException and a domain exception?

## Part B: Build an API
In AP2's mini-project, implement and test:
1. `POST /v1/documents` create; return 201 with server-generated ID/time.
2. `GET /v1/documents/{id}`; 404 if missing.
3. `GET /v1/documents?limit=&cursor=&status=` with limit bounds and cursor.
4. `PATCH /v1/documents/{id}`; update only supplied fields; empty patch -> 422.
5. `DELETE /v1/documents/{id}` -> 204; repeated delete policy documented.
6. `GET /healthz`, `/readyz`.
7. Add request ID middleware and include the ID in response header and error body.
8. Add an exception handler for duplicate source URI -> 409 Problem Details.
9. Add a fake repository dependency and test that tests do not share data.
10. Add OpenAPI examples and inspect `/docs` and `/openapi.json`.

## Part C: Debug
1. A route `async def` calls `requests.get()` and slows every request.
2. Pydantic output leaks `password_hash` from a DB model.
3. `tags: list[str] = []` is used as a model default.
4. TestClient does not run app startup and `app.state.client` is missing.
5. Workers=4, each has its own in-memory `dict`; a create on worker 1 is 404 on worker 2.
6. `PATCH` uses a full `DocumentIn`, making callers resend every field.
7. Endpoint returns 200 with `{"error":"not found"}`.
8. Startup runs an LLM call during module import; pytest collection hangs.

## Part D: Design
Design a FastAPI structure for a RAG service with `/chat`, `/documents`, `/jobs`, `/search`, auth, Redis and Postgres. Show modules, dependencies and where tenant filtering happens. Identify which endpoints are sync, async, streaming and queued.

## Part E: Quick quiz
1. FastAPI's default invalid body status?
2. How do you exclude unset fields when dumping a PATCH model?
3. What route returns generated OpenAPI JSON?
4. Do multiple Uvicorn workers share Python memory?
5. Which client should be used for sync HTTP I/O in an async endpoint?

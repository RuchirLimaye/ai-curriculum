# 01 - HTTP and REST: Worksheet

## Part A: Concepts
1. Safe vs idempotent; is DELETE idempotent? Is POST?
2. 401 vs 403; 502 vs 504; 200 vs 202.
3. Why is POST unsafe to retry? Explain idempotency keys.
4. What information belongs in a path vs query vs request body?
5. Why does a URL fragment not reach the API server?
6. Why can filtering a right-side column in WHERE turn a LEFT JOIN into an INNER JOIN? (API filter analogy.)
7. Offset vs cursor pagination; when choose each?
8. What is ETag / If-Match useful for?
9. Which changes are backwards-compatible? Give three breaking changes.
10. How should an API represent validation errors consistently?
11. Why should a long ingestion job return 202 instead of holding a request open?
12. Why must tenant scope be enforced on the server, not trusted from a client-supplied filter?
13. Why is CORS not an authentication mechanism?
14. What does `Retry-After` mean on a 429?
15. What fields belong in an OpenAPI contract for a file-upload endpoint?

## Part B: Design a resource API
Design endpoints and example JSON for an internal document-management API:
- create document (client sends title, URI or upload token); return id/status
- list documents by status and cursor; max page size 100
- get one document
- delete one document
- start re-ingestion (async job)
- get job status and result
- search chunks with query, top_k, optional doc_type filter
For each operation give method/path, request, success status/body/headers, errors, auth scope, idempotency/retry behaviour.

## Part C: OpenAPI tasks
Use AP1's `openapi.yaml`:
1. Identify every endpoint, request schema and response code.
2. Add `PATCH /v1/documents/{id}` with optional title and metadata.
3. Add `429` response with `Retry-After` to search.
4. Add a request/response example for 202 ingestion jobs.
5. Validate the OpenAPI file with `python -m openapi_spec_validator` or Swagger Editor; report/fix errors.

## Part D: Debug these
1. Client retries `POST /payments` after timeout and charges twice. Design a fix.
2. `/documents?limit=10000` crashes the DB. What should the API enforce?
3. API returns a stack trace and DB hostname on 500. Fix the contract and logging.
4. A browser reports CORS error but curl succeeds. What is CORS and what do you check?
5. New API release makes `created_at` a number instead of string; old clients break. What process prevents this?
6. User A changes `tenant_id` in a request body to access user B's document. Where should authorization live?

## Part E: Quick quiz
1. Status for created resource? For queued work? For rate limit?
2. Which header tells the created resource URI?
3. Which method replaces a resource? Which partially updates it?
4. Which HTTP method is commonly used for CORS preflight?
5. What does OpenAPI describe?

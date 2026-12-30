# 01 - HTTP and REST: Notes

Goal: design APIs that are predictable, safe, versionable and usable by web clients, services and AI apps. Understand the HTTP request/response model deeply enough to debug with curl and write a good OpenAPI contract before coding.

## Contents
1. API and protocol mental models
2. HTTP request and response anatomy
3. Methods, safety and idempotency
4. Status codes and error contracts
5. REST resource design
6. Headers, content negotiation, caching
7. Pagination, filtering and sorting
8. Versioning and backwards compatibility
9. Idempotency keys and retries
10. Rate limiting and quotas
11. OpenAPI-first design
12. Long-running jobs and webhooks
13. Security considerations
14. API design for AI services
15. API debugging workflow

---

## 1. API and protocol mental models

An **API** is a contract for software to communicate. HTTP is a request/response protocol: the client opens a connection, sends a request, gets a response. Each HTTP request is independent (stateless); the application persists state in a DB/cache or passes identity in a token.

```mermaid
sequenceDiagram
    participant C as Client
    participant DNS as DNS
    participant G as Gateway / proxy
    participant A as API service
    participant DB as Database
    C->>DNS: api.example.com?
    DNS-->>C: IP address
    C->>G: TCP + TLS, HTTP request
    G->>A: route /v1/documents
    A->>DB: parameterised query
    DB-->>A: rows
    A-->>G: status + headers + JSON body
    G-->>C: HTTP response
```

Layers to recognise: HTTP semantics (methods/status/headers), transport (TCP/QUIC), TLS (confidentiality/authentication), and application contract (JSON schema and business meanings).

## 2. HTTP request and response anatomy

Request:
```http
POST /v1/documents?include=metadata HTTP/1.1
Host: api.example.com
Authorization: Bearer <token>
Content-Type: application/json
Accept: application/json
X-Request-ID: 8fa1...

{"title":"Refund policy","source_uri":"s3://kb/refund.pdf"}
```
Response:
```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /v1/documents/doc_42
ETag: "sha256:abc..."

{"id":"doc_42","title":"Refund policy","status":"queued","created_at":"2025-03-14T12:00:00Z"}
```
- **URL**: scheme, host, port, path, query. The URL fragment (`#...`) never reaches the server.
- **Headers** carry metadata; body carries the representation. `Content-Type` describes the body sent; `Accept` says what response types the client accepts.
- JSON should be UTF-8. Use consistent date/time format (RFC 3339/ISO-8601 with timezone, normally UTC).
- HTTP/1.1 requires `Host`; HTTP/2 multiplexes streams; HTTP/3 runs over QUIC/UDP.

## 3. Methods, safety and idempotency

| Method | Intended use | Safe? | Idempotent? |
|---|---|---:|---:|
| GET | retrieve a resource | yes | yes |
| HEAD | GET headers only | yes | yes |
| POST | create/action, submit query | no | no (unless key/contract makes it so) |
| PUT | replace a resource at known URI | no | yes |
| PATCH | partial update | no | depends on patch semantics |
| DELETE | delete a resource | no | yes (repeating should leave it deleted) |
| OPTIONS | capabilities/CORS preflight | yes | yes |

**Safe** means the method should not change server state. **Idempotent** means repeating the same request has the same intended effect. Network clients may retry GET automatically, but should not blindly retry POST: the server might have completed it even if the response was lost. Use an idempotency key for operations such as payment or document submission.

## 4. Status codes and error contracts

| Code | Meaning | Example |
|---|---|---|
| 200 | OK | GET success, ordinary update |
| 201 | Created | resource created; usually include `Location` |
| 202 | Accepted | async work queued; return job URI |
| 204 | No Content | successful deletion with no response body |
| 301/308 | permanent redirect | URL moved (308 preserves method) |
| 304 | Not Modified | cache validation succeeded |
| 400 | malformed request | invalid JSON syntax |
| 401 | unauthenticated | missing/invalid credentials; include `WWW-Authenticate` |
| 403 | forbidden | authenticated but lacks permission |
| 404 | not found | resource absent (or intentionally hidden) |
| 409 | conflict | duplicate idempotency key with different payload, state conflict |
| 412 | precondition failed | `If-Match`/ETag mismatch |
| 413 | content too large | upload size limit |
| 415 | unsupported media type | expected JSON, got XML |
| 422 | semantic validation failed | Pydantic request validation (FastAPI default) |
| 429 | rate limited | return `Retry-After` |
| 500 | internal error | unexpected server bug; do not leak stack traces |
| 502/503/504 | upstream/gateway unavailable/timeout | LLM provider down or gateway timed out |

Pick one **stable error shape**, e.g. RFC 9457 Problem Details:
```json
{"type":"https://api.example.com/problems/validation","title":"Validation failed","status":422,
 "detail":"The request body has invalid fields.","instance":"/v1/documents","request_id":"...",
 "errors":[{"field":"title","code":"too_short"}]}
```
Never return raw exception messages, SQL, stack traces, secrets, or internal hostnames.

## 5. REST resource design

REST is a style, not a framework: resources have stable identifiers and representations; standard HTTP semantics operate on them.

| Less RESTful | Better resource design |
|---|---|
| `POST /getDocument?id=42` | `GET /v1/documents/42` |
| `POST /createDocument` | `POST /v1/documents` |
| `POST /deleteDocument/42` | `DELETE /v1/documents/42` |
| `GET /searchDocuments?q=x` | `GET /v1/documents?query=x` or `POST /v1/searches` for complex body |
| `POST /process` | `POST /v1/documents/42/ingestion-jobs` (action becomes a resource) |

Rules:
- Nouns, plural collection names; use nested resources only for a clear ownership relation (`/documents/{id}/chunks`).
- Prefer shallow paths (max ~2-3 levels); filter across collections via query params.
- `POST /collection` creates server-assigned IDs; `PUT /collection/{id}` replaces at client-chosen ID; `PATCH` updates fields.
- Consistent naming and JSON shapes; use `snake_case` or `camelCase` consistently.
- Do not expose DB table/column layout as the public contract; use response DTOs.
- Use separate endpoints for different representations only when semantics differ, e.g. `/documents/{id}/download`.

## 6. Headers, content negotiation, caching

- `Content-Type: application/json`; `Accept: application/json`; `Authorization: Bearer ...`; `X-Request-ID`; `Retry-After`.
- `ETag` is a representation version (often a hash). `If-None-Match: <etag>` -> 304, saving bandwidth; `If-Match` enables optimistic concurrency (412 if stale).
- `Cache-Control: private, max-age=60` for per-user responses; `public` only for truly public content; `no-store` for sensitive responses.
- `Vary: Accept-Encoding, Authorization` tells caches which headers affect the response. Shared caching of auth-dependent answers is dangerous.
- Compression: gzip/br; avoid compressing already-compressed files and SSE streams.
- CORS is a **browser** policy. Configure exact allowed origins, methods and headers; never use `*` with credentials.

## 7. Pagination, filtering and sorting

Offset pagination:
`GET /v1/documents?limit=20&offset=40&sort=-created_at`.
Simple, but deep offsets scan/discard rows and concurrent inserts shift pages.

Cursor/keyset pagination (recommended for changing/large datasets):
`GET /v1/documents?limit=20&cursor=eyJjcmVhdGVkX2F0Ijoi...`.
Cursor encodes the last sort key (e.g. `(created_at,id)`); server filters `< last_key`, preserving stable pages. Return:
```json
{"items":[...],"next_cursor":"...","has_more":true}
```
Validate `limit` (e.g. 1-100), allowed filter/sort fields (whitelist; never splice raw SQL), and cursor format/signature. Avoid returning total count on huge tables unless requested (expensive).

## 8. Versioning and backwards compatibility

- URI versioning (`/v1/...`) is simple and common; header/media-type versioning exists but is less visible.
- **Additive changes** are generally safe: optional response fields, new endpoints, optional query filters. Breaking: remove/rename field, change type/meaning, make optional field required, change auth/semantics.
- Clients should ignore unknown response fields; servers should tolerate unknown optional fields only if policy permits.
- Deprecate: announce, set `Deprecation` / `Sunset` headers, provide migration guide, measure usage, support overlap period.
- OpenAPI schema diff in CI can detect breaking changes (oasdiff, Optic).

## 9. Idempotency keys and retries

For `POST /v1/payments` or document ingestion:
1. Client sends unique `Idempotency-Key` (UUID) and request body.
2. Server stores `(tenant,key,request_hash,status,response)` under a unique constraint.
3. First request executes once and saves response atomically with the effect.
4. Retry with same key + same body returns saved response; same key + different body -> 409.
5. Retain key for a documented TTL (e.g. 24h); do not rely on an in-memory dict across replicas.

All downstream calls need timeouts. Retry only transient failures (timeouts, 429/5xx) with exponential backoff+jitter and `Retry-After`; impose an overall deadline to avoid retry amplification.

## 10. Rate limiting and quotas

- **Rate**: requests/sec or tokens/minute; **quota**: total tokens/$ per day/month. Apply per API key/user/tenant/model.
- Token bucket permits bursts, sliding window gives accurate rolling limit, fixed window is simplest but boundary-bursty. Redis-backed implementation in [02-data DMP2](../../05-data-engineering/02-nosql-and-caching/mini-project/README.md).
- On limit: `429 Too Many Requests`, `Retry-After`, optionally `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` headers.
- Protect expensive endpoints separately (`/chat`, embeddings, vision inference). Set max request size, max prompt tokens, max agent steps, and per-tenant budget.

## 11. OpenAPI-first design

OpenAPI is a language-neutral JSON/YAML contract for paths, parameters, schemas, auth and responses. Swagger UI and ReDoc are generated from it. **Design-first**: write the contract, review with clients, then implement; **code-first**: framework generates it from routes/models. Even code-first APIs need schema review and snapshots.

A good contract defines: request/response examples, required vs optional, bounds/formats, all error responses, pagination, auth scopes, idempotency, rate-limit headers, deprecation, streaming behaviour, file size limits.

## 12. Long-running jobs and webhooks

Do not hold an HTTP request open for a 10-minute ingestion job.
1. `POST /v1/documents` returns `202 Accepted`, `Location: /v1/jobs/job_123`, `{job_id,status:"queued"}`.
2. Worker processes asynchronously.
3. Client polls `GET /v1/jobs/job_123` (`queued/running/succeeded/failed`, progress, result/error) or registers a webhook.
4. Results available at `/v1/jobs/job_123/result`; job records have expiry/retention.

Webhooks: sign payload (HMAC), include event id/timestamp, receiver deduplicates, retry with backoff, timeout quickly, expose delivery logs. Do not treat webhook delivery as exactly once.

## 13. Security considerations

- TLS everywhere; authN (who) separate from authZ (what allowed).
- Validate input size/type/ranges; parameterise DB queries; output encode; safe file paths; no SSRF (allow-list outbound URLs); prevent mass assignment.
- Least privilege and tenant scoping in every query; test cross-tenant access.
- API keys in headers, never URL; hash stored API keys; rotate/revoke; do not log secrets.
- CORS allow-list, CSRF protection for cookie auth, secure cookies (`HttpOnly`, `Secure`, `SameSite`).
- Request IDs and audit logs, but redact PII/secrets; consistent error messages reduce information leaks.

## 14. API design for AI services

| Endpoint | Notes |
|---|---|
| `POST /v1/chat/completions` | request messages, model, temperature; response id/usage; SSE streaming variant |
| `POST /v1/embeddings` | batch input, model, dimensions; max batch and token limits |
| `POST /v1/search` | query, filters, top_k, return chunks/scores/citations; ACL enforced server-side |
| `POST /v1/documents` | multipart or presigned upload; async job id |
| `GET /v1/jobs/{id}` | status/progress/result/error |
| `POST /v1/vision/detections` | image upload/URL (URL allow-list), size/resolution limits, boxes/classes/confidence |

- Return structured outputs with schemas; include `usage` and request/model ids; stream tokens for perceived latency.
- Cap `max_tokens`, `top_k`, image dimensions and batch sizes. Validate content types. Set upstream timeouts, retries, fallbacks and circuit breakers.
- Do not expose internal prompts, tool credentials, chain-of-thought or hidden system state.
- Keep API version independent from model version; expose `model` explicitly or via a documented default.

## 15. API debugging workflow

1. `curl -v` to inspect request/response and TLS.
2. Check status and error JSON; check request id.
3. Server logs/traces by request id; distinguish client (4xx) from server/upstream (5xx).
4. Verify schema (`/openapi.json`, Swagger UI); inspect exact payload.
5. Check timeout at client, gateway, app, DB/LLM.
6. Reproduce in tests with an in-memory client; then load test.

```bash
curl -i http://127.0.0.1:8000/health
curl -i -X POST http://127.0.0.1:8000/v1/items -H 'Content-Type: application/json' -d '{"name":"x"}'
curl -N -H 'Accept: text/event-stream' http://127.0.0.1:8000/v1/stream
curl -o /dev/null -s -w '%{http_code} %{time_total}\n' URL
```

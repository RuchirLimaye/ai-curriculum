# 01 - HTTP and REST: Cheatsheet

## Methods
| Method | Use | Safe | Idempotent |
|---|---|---:|---:|
| GET | read | yes | yes |
| HEAD | headers | yes | yes |
| POST | create/action | no | no (use idempotency key) |
| PUT | replace at known URI | no | yes |
| PATCH | partial update | no | depends |
| DELETE | delete | no | yes |
| OPTIONS | CORS/capabilities | yes | yes |

## Status codes
`200` OK | `201` Created + Location | `202` Accepted async job | `204` No Content | `304` Not Modified | `400` malformed | `401` unauthenticated | `403` forbidden | `404` not found | `409` conflict | `412` ETag precondition | `413` too big | `415` wrong media type | `422` validation | `429` rate limit + Retry-After | `500` internal | `502/503/504` upstream/gateway errors

## Headers
Request: `Authorization: Bearer ...`, `Content-Type: application/json`, `Accept`, `Idempotency-Key`, `X-Request-ID`, `If-None-Match`, `If-Match`.
Response: `Content-Type`, `Location`, `ETag`, `Cache-Control`, `Vary`, `Retry-After`, `Deprecation`, `Sunset`.

## REST conventions
- Nouns/plural resources: `/v1/documents`, `/v1/documents/{id}/chunks`.
- GET collection supports validated filters and pagination.
- POST collection creates, PUT replaces, PATCH partially updates, DELETE removes.
- Async long jobs: POST -> 202 + job URL; GET job status.
- Stable JSON names/date formats; errors use one consistent Problem Details shape.

## Pagination
Offset: `?limit=20&offset=40` (simple, deep pages slow/unstable).
Cursor: `?limit=20&cursor=<opaque signed token>`; sort by stable `(created_at,id)`; return `items,next_cursor,has_more`.

## Error shape (Problem Details style)
```json
{"type":".../validation","title":"Validation failed","status":422,"detail":"...","request_id":"...","errors":[{"field":"name","code":"too_short"}]}
```

## Idempotent POST
`Idempotency-Key` + unique `(tenant,key)` row storing request hash and response; same key/body returns same response; same key/different body -> 409; persist atomically with side effect.

## Retry policy
Retry: timeout, connection reset, 429 (honour `Retry-After`), 502/503/504. Do not blindly retry POST without idempotency. Backoff: `min(cap, base * 2**attempt) + random_jitter`; include total deadline.

## OpenAPI checklist
Paths/methods, request+response schemas/examples, required/optional, bounds/formats, all error codes, auth scopes, pagination, idempotency, rate limits, file-size limits, streaming contract, deprecation.

## curl
```bash
curl -v URL
curl -i URL
curl -X POST URL -H 'Content-Type: application/json' -d '{"name":"x"}'
curl -N -H 'Accept: text/event-stream' URL
curl -o /dev/null -s -w '%{http_code} %{time_total}\n' URL
```

## Security checklist
TLS; authN + authZ; validate size/type; tenant filter in every DB/search query; parameterised SQL; no secrets in URL/logs/errors; CORS allow-list; SSRF allow-list; audit logs with redaction.

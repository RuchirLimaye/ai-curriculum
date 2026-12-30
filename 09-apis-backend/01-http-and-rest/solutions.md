# 01 - HTTP and REST: Solutions

## Part A
1. Safe means intended not to change state; idempotent means repeating has the same intended effect. DELETE is idempotent (first removes, repeats leave absent); POST is normally not (repeats can create/charge twice).
2. 401: missing/invalid authentication; 403: authenticated but lacks permission. 502: proxy/upstream returned invalid/no response; 504: upstream timed out. 200: completed; 202: accepted and queued, not completed yet.
3. Server may have executed the action but the response was lost, so the retry duplicates it. A persisted idempotency key maps repeated same-body requests to the original result.
4. Path identifies a resource; query modifies a read/list request (filter/sort/page); body carries a representation or complex command input. Never put secrets/large payload in URLs.
5. The fragment is client-side navigation; it is not sent in the HTTP request.
6. A non-matching right row has NULL right columns; WHERE rejects NULL/false, discarding the left row. Put the right-side filter in the join condition or use an explicit EXISTS.
7. Offset is easy for small/stable lists; cursor/keyset is efficient and stable for large or changing datasets.
8. ETag is a representation version/hash. If-None-Match supports caching/304; If-Match enforces optimistic concurrency and prevents overwriting a newer version (412).
9. Usually safe: add optional response fields, add an endpoint, add optional query filter. Breaking: remove/rename a field, change its type/meaning, require a previously optional field, change auth semantics.
10. Stable Problem Details shape: type/title/status/detail/instance/request id plus structured field errors; same shape across endpoints, no internals.
11. Avoids gateway/client timeouts and occupies no server worker during a long operation; client polls or receives webhook/event.
12. Client filters are untrusted; a malicious user can remove/change them. Derive tenant from authenticated identity and enforce in every SQL/vector query (ideally RLS too).
13. CORS controls which browser origins may read responses; non-browser clients ignore it. It does not authenticate users or block curl/server-side requests.
14. Seconds or HTTP date before the client may retry. Client should honour it and add jitter.
15. Allowed MIME types, max size, auth scope, multipart fields or presigned flow, 202/job response, 413/415/422/401/403/429 errors, retention, checksum, upload timeout, examples.

## Part B (sample API)
| Operation | Method/path | Success | Notes |
|---|---|---|---|
| create | POST `/v1/documents` | 202 + `Location: /v1/jobs/{id}`, `{document_id,job_id,status}` | `documents:write` scope, Idempotency-Key, retry safe with key |
| list | GET `/v1/documents?status=...&limit=...&cursor=...` | 200 `{items,next_cursor,has_more}` | `documents:read`; cap limit 1-100 |
| get | GET `/v1/documents/{id}` | 200 document | 404 if absent/not visible |
| delete | DELETE `/v1/documents/{id}` | 204 | `documents:delete`; idempotent; enforce owner/tenant |
| re-ingest | POST `/v1/documents/{id}/ingestion-jobs` | 202 job representation + Location | Idempotency-Key; `documents:write` |
| job | GET `/v1/jobs/{job_id}` | 200 `{status,progress,result,error}` | owner/tenant scope; 404 outside scope |
| search | POST `/v1/search` with `{query,top_k,doc_type}` | 200 `{items:[{chunk_id,text,score,source,page}]}` | `search`; cap top_k; ACL filtering server-side; 429 + Retry-After |

Example 202: `{"document_id":"d_123","job_id":"j_456","status":"queued","created_at":"2025-03-14T12:00:00Z"}`.

## Part C
See `openapi.yaml`: one `POST /v1/documents`, list/get/delete, jobs, search. Extend schemas and response maps. Use `openapi-spec-validator` or a web Swagger editor; remove unresolved `$ref`s and ensure every operation has a response.

## Part D
1. Client-generated idempotency key; DB unique constraint on `(tenant_id,key)`; persist request hash + result in same transaction as payment; same body returns saved result; different body -> 409.
2. Validate/cap `limit` (e.g. 100), use cursor pagination, statement timeout, return 400/422 on invalid values.
3. Catch unexpected exceptions at boundary; return generic 500 Problem Details with request id; log stack trace internally with request id; redact secrets/PII; never include host or SQL in response.
4. Browser same-origin policy blocks JS reading cross-origin response; check server `Access-Control-Allow-Origin`, preflight OPTIONS, allowed headers/methods, credentials config and exact origin. curl does not enforce CORS.
5. Contract-first OpenAPI, schema diff in CI, semantic versioning/deprecation, contract tests against old clients, additive evolution only in v1.
6. Server derives tenant from authenticated token/API key; authorisation service/dependency checks permission before lookup; SQL includes tenant filter/RLS; never trust body tenant id.

## Part E
1. 201; 202; 429.
2. `Location`.
3. PUT; PATCH.
4. OPTIONS.
5. HTTP API paths, operations, parameters, schemas, responses, auth and metadata in a machine-readable contract.

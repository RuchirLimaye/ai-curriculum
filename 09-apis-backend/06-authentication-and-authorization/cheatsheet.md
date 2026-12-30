# 05 - Auth and API Security: Cheatsheet

## Status semantics
- 401: absent/invalid credentials + `WWW-Authenticate`
- 403: authenticated, lacks permission
- 404: optional concealment of cross-tenant resource existence

## Identity / policy
1. Authenticate -> `Principal(subject, tenant_id, scopes, key_id)`.
2. Require scope for operation.
3. Enforce tenant/ACL in the data query itself.
4. Filter output; audit without secrets.

## API keys
Random high entropy; transmit only over TLS in Authorization/header; never URL. Store hash/HMAC, show once, scope, expire, rotate with overlap, revoke, rate limit. Don't log it.

## JWT/OIDC
Verify signature + configured algorithm + issuer + audience + `exp`/`nbf` + key rotation. JWT is signed, not encrypted. OIDC Authorization Code + PKCE for users; client credentials for services. ID token is not API access token.

## Tenant isolation
```sql
SELECT * FROM documents WHERE id = :id AND tenant_id = :principal_tenant;
```
Tenant comes from authenticated principal, never caller-selected query/body. Include tenant in cache keys, vector filters, unique constraints and job context.

## Browser controls
CORS != auth. Exact allowed origins; no wildcard + credentials. Cookie auth -> CSRF defense (SameSite + token/origin). TLS, CSP/HSTS as appropriate.

## AI-specific
ACL-filter before model; retrieved text is untrusted; tool allowlists + server authorization; budget tokens/spend; redact prompts, chunks, keys; isolate vector namespaces/caches by tenant.

## Security tests
401 missing/revoked, 403 wrong scope, cross-tenant ID denial, expiry/audience, exact CORS, quotas, no secret echo/log, job tenant propagation.

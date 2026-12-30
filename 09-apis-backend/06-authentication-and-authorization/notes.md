# 05 - Authentication and API Security: Notes

Goal: protect API identity, authorization, tenant data and secrets. Security belongs in every route/data query, not only login middleware.

## 1. Threat model first
Identify assets (documents, embeddings, model spend, credentials), actors (anonymous, authenticated tenant, operator), trust boundaries (browser/API, API/worker, API/database/provider), and abuse cases. Model at least: credential theft, broken object-level authorization, tenant-ID tampering, replay, brute force, SSRF, injection, quota abuse, sensitive-data leakage, dependency compromise and denial of service.

## 2. Authentication vs authorization
- **Authentication** answers who/what is calling (principal: user, service, tenant).
- **Authorization** answers which action/resource is allowed (policy, role, scope, ownership).
- **Identity** may be a human user or machine client; establish tenant membership separately from the token's claimed tenant.
- Return 401 for missing/invalid authentication (include `WWW-Authenticate`); 403 for authenticated but insufficient permission. Some systems use 404 to avoid confirming a cross-tenant object's existence.

## 3. API keys
Suitable for simple server-to-server integrations; not ideal for browser apps or user delegation.
- Generate high entropy with cryptographic randomness; display once. Prefix for key ID/rotation, secret never logged.
- Send in `Authorization: Bearer ...` or a dedicated header over TLS; never URL/query string.
- Store a one-way hash/HMAC, not plaintext. Compare safely; map to metadata (tenant, scopes, created/last-used, expiry, revoked).
- Support overlapping old/new keys for rotation; revoke immediately; scope and rate-limit each key.
- Never reuse keys across tenants/environments. Avoid secrets in source control, images and logs; use secret manager.

## 4. OAuth2 and JWT
OAuth2 is an authorization framework; OpenID Connect adds identity claims. For user login prefer a trusted OIDC provider and Authorization Code + PKCE. For machine-to-machine, client credentials with short-lived access token.

JWT is a signed claims container, not encrypted. Validate signature with configured algorithm/key, issuer (`iss`), audience (`aud`), expiry (`exp`), not-before (`nbf`) and key ID/rotation; allow small clock skew. Do not accept `alg=none`, trust token-selected algorithms, or fetch arbitrary `jku` URLs. Avoid sensitive data in claims. Short lifetime limits exposure; refresh tokens need rotation/replay detection and secure storage.

- Access token: short-lived, narrow audience/scopes.
- ID token: client authentication/session identity, not API authorization token.
- Never decode-only: signature and claims must be verified.
- Revocation is difficult for stateless JWT; use short TTL, denylist/session version, introspection or opaque tokens when immediate revocation matters.

## 5. Scopes, roles and object-level authorization
Scopes represent granted capabilities (`documents:read`, `documents:write`); roles group permissions. Enforce at route/service boundaries and then enforce ownership/tenant on every object query. Do not trust `tenant_id` supplied in request body/path as proof.

```python
principal = require_scope("documents:read")
doc = await repo.get(document_id, tenant_id=principal.tenant_id)
if doc is None: raise NotFound()
```
Tenant predicates should be in SQL queries (`WHERE tenant_id = :principal_tenant`) not in a later Python filter. Include tenant in unique keys and cache keys. Background jobs carry immutable tenant/actor context and re-authorize at execution where needed.

## 6. Common web/API security controls
- TLS everywhere; HSTS for browser-facing domains; modern TLS configuration.
- CORS is not authentication. Exact origin allowlist; wildcard + credentials is unsafe. CORS controls browser reads, not curl/server calls.
- CSRF matters for cookie-authenticated state-changing requests; use SameSite cookies plus CSRF token/origin checks. Bearer tokens in Authorization headers avoid ambient cookie behavior but need secure storage.
- Input validation and output filtering; parameterized SQL; context-aware HTML encoding; never `eval` user input.
- Request body/field length limits, pagination caps, rate/concurrency/token budgets, request deadlines and quotas.
- SSRF: allowlist schemes/hosts, block loopback/private/link-local/metadata addresses, validate DNS and redirects, egress proxy; don't accept arbitrary provider URLs.
- Security headers and safe error responses; secrets/PII/prompt content out of logs; redact structured fields.
- Dependency pinning, vulnerability scanning, least-privilege service identities, secret rotation and audit trails.

## 7. AI/RAG-specific controls
- Treat retrieved documents and tool output as untrusted data; prompt injection is not authorization. Model must not decide tenant access.
- Enforce retrieval filters at the vector DB query by tenant/ACL before sending context to model; verify citations belong to authorized sources.
- Tool calls use explicit allowlisted tools and server-side authorization; never execute arbitrary generated SQL/URLs/shell commands.
- Limit tokens, model spend, parallel requests and tool recursion; rate limit per tenant and key.
- Avoid logging prompts, retrieved confidential chunks, API keys or raw model output by default. Have retention/consent controls.
- Prevent vector cross-tenant leakage in namespaces, filters, caches, dedupe and analytics; deletion must propagate to indexes.

## 8. Error handling and abuse response
Make errors uniform and non-revealing; authentication failures should not expose whether a key exists. Log security events (key ID, actor, action, resource ID, outcome, request ID) without credentials. Alert on repeated failures, unusual token spend, tenant enumeration and sudden rate spikes. Do not log full bearer headers or passwords.

## 9. Testing security invariants
Test unauthenticated 401; invalid/revoked key 401; valid wrong scope 403; tenant A cannot read/update/delete tenant B; guessed IDs don't leak; CORS preflight exact origins; rate limits; expired/wrong-audience token; secret not in response/log; async job propagates tenant identity. Include negative tests as first-class acceptance criteria.

## 10. Checklist before production
1. Inventory data classes, tenants, actors and provider egress.
2. Define auth scheme and lifecycle (issue, rotate, revoke, expiry).
3. Enforce scopes and per-object tenant ownership on all paths.
4. Check retrieval ACL before model context; safe tool allowlist.
5. Set quotas, payload/time/concurrency limits.
6. Configure TLS, CORS/CSRF as relevant, secret manager, logs/redaction.
7. Run security tests and threat-model changes; audit operations and deletion.

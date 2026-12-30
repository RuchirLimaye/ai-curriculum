# 05 - Auth and API Security: Worksheet

## A. Concepts
1. Explain authentication vs authorization; 401 vs 403.
2. Which OAuth grant is appropriate for browser login? Why PKCE?
3. What JWT checks must be verified? Is JWT encrypted?
4. How should API keys be generated, stored, rotated and revoked?
5. Why is CORS not an API access control?
6. What is broken object-level authorization? Give tenant example.
7. Why is tenant filtering in application memory weaker than DB predicate?
8. How do you prevent CSRF for cookie-based auth?
9. Name four SSRF protections.
10. How does prompt injection differ from access control?
11. Which boundaries in RAG must enforce ACLs?
12. What can safely appear in an audit log?

## B. Coding
1. Implement a principal dependency that resolves an opaque API key to tenant + scopes and returns correct 401/403.
2. Implement tenant-scoped `GET /documents/{id}`; prove tenant B cannot read A's record.
3. Add a key revoke/rotate mechanism and test old/new overlap.
4. Add exact-origin CORS tests; demonstrate a disallowed Origin gets no allow-origin header.
5. Add a per-tenant request/token budget; test rejection and reset policy.
6. Design JWT verification configuration with a fixed algorithm, issuer, audience, expiry and rotation; do not hand-roll crypto.
7. Add redaction test verifying API key never appears in response/log record.

## C. Threat-model scenario
An LLM tool accepts `url` from user, fetches it, searches the vector database, and returns top chunks. List risks and the server-side controls required at each hop.

## D. Quick quiz
1. Should tenant_id from request body define access?
2. Does JWT payload encryption happen by default?
3. Is a CORS allowlist enough to block non-browser callers?
4. What is the principle of least privilege?

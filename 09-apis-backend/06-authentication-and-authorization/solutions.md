# 05 - Auth and API Security: Solutions

## A
1. Authentication identifies caller; authorization decides permitted operation/resource. 401 means credentials absent/invalid; 403 means identity established but permission missing.
2. Authorization Code + PKCE; PKCE binds code exchange to initiating client and prevents interception attacks; use a trusted OIDC provider.
3. Verify signature/key, fixed algorithm, issuer, audience, expiry, not-before, key rotation; JWT is signed/encoded, not encrypted.
4. CSPRNG high entropy, transmit over TLS, store one-way hash/HMAC, display once, metadata/scope/expiry, overlap rotation, revoke, rate-limit, never log.
5. It is browser policy only; non-browser clients ignore it and it does not authenticate callers.
6. API checks a valid user but not object ownership, e.g. tenant B changes `/documents/A-id` and receives tenant A's file.
7. It risks fetching unauthorized data into memory/caches and accidental output, and creates gaps across code paths; DB predicate makes authorization part of every fetch.
8. SameSite cookies plus unpredictable CSRF token and/or Origin/Referer validation for state changes; TLS and secure cookie flags.
9. Scheme/host allowlist, block private/loopback/link-local/metadata IPs, resolve/check DNS and redirects, egress firewall/proxy, response size/time cap.
10. Prompt injection attempts to influence model behavior; access control is enforced deterministically by server/data layer and must not be delegated to model instructions.
11. Before vector retrieval/context assembly, in cache keys and citation/output checking, and when invoking tools or async jobs.
12. Actor/key ID, tenant, request ID, resource/action, outcome, timestamp; never raw credentials or unnecessary prompts/content.

## B
AP5 project provides executable API-key principal resolution, scope check, tenant-scoped record lookup and isolation tests. JWT/OIDC should use a maintained library and provider discovery/JWKS configured from trusted issuer; do not implement signature primitives yourself.

## C
Risks: arbitrary URL SSRF (metadata/private services, redirect/DNS tricks), untrusted HTML/file/parser payload, credential forwarding, unbounded latency/body, cross-tenant retrieval, prompt injection in chunks, data exfiltration via model/tool, token-cost abuse and sensitive logs. Controls: server-managed provider allowlist (prefer no caller URL), egress controls and DNS/redirect checks, strict timeout/byte caps, authenticate and scope-check, DB/vector tenant ACL filter before retrieval, treat chunks as data, tools allowlisted and independently authorized, output policy, per-tenant quotas, log redaction and audit.

## D
1. No; derive from authenticated principal.
2. No.
3. No; it only constrains browser JavaScript.
4. Grant only the permissions needed for the specific actor/service/task, and no more.

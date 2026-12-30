# 02 - Authentication & Authorization — Notes

## 1. Problem Statement
Verify caller identity (OAuth2/OIDC/JWT) and enforce object-level RBAC/ABAC tenant isolation.

## 2. Prerequisites
[09-apis-backend/06-authentication-and-authorization](../../09-apis-backend/06-authentication-and-authorization/notes.md)

## 3. Intuitive Explanation
Authentication proves *who* you are; Authorization proves *what* you can access. Always bind tenant_id from the verified token—never from a request body parameter.

## 4. Formal Definition
- **RBAC:** Role -> Permissions.
- **ABAC:** Policy evaluates `(subject, action, resource, context)` attributes.

## 5. Mathematical Derivation
Tenant isolation invariant: `resource.tenant_id == token.tenant_id` checked at the data-access boundary.

### Detailed Mechanics
1. **BOLA/IDOR Prevention:** Always filter database queries by `WHERE id = :id AND tenant_id = :token_tenant_id` so attackers cannot enumerate sibling tenant records.

## 6. Worked Examples
User in `tenant_a` requesting `doc_123` owned by `tenant_b` receives `403` or `404`.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Multi-tenant RAG APIs, MCP tool authorization, OIDC/JWT validation.

## 9. Limitations & Failure Modes
Accepting `alg: none` JWTs or trusting unverified `tenant_id` headers.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
RFC 6749 (OAuth 2.0); OpenID Connect Core 1.0.

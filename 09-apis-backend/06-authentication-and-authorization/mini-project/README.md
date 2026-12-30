# AP5 - API keys, scopes and tenant isolation

**Goal:** make the server derive tenant identity from a verified credential, enforce scopes, and constrain record lookup to the principal's tenant.

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest -q
```

## Design
`create_app` receives an explicit key registry. Demo keys are hashed with SHA-256 at app construction; the request dependency hashes the presented credential and compares candidate hashes with `hmac.compare_digest`. The resulting `Principal` contains subject, tenant, scopes and key ID. The API never accepts tenant identity from request data. The repository lookup requires both record ID and principal tenant. Missing/invalid credentials return 401 with `WWW-Authenticate`; missing scope returns 403; a cross-tenant/missing resource returns the same 404.

## Tests
- no/invalid API key -> 401
- correct key -> principal response excludes credential
- missing scope -> 403
- tenant A cannot discover/read tenant B's record
- tenant-scoped endpoint works for owner

## Production caveats
A process-local registry and bare SHA-256 are for demonstration. Use high entropy keys, store a keyed HMAC or slow hash according to threat model, durable lifecycle/revocation/audit, secret manager, TLS, per-key rate limits and constant-time verification. Use OIDC/JWT with a maintained library for user identity, and tenant predicates in every DB/vector/cache query. Avoid storing production plaintext keys in app configuration.

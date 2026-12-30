from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, SecurityScopes


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    scopes: frozenset[str]
    key_id: str


KEYS = {
    "demo-key-tenant-a": Principal("service-a", "tenant-a", frozenset({"documents:read"}), "key-a"),
    "demo-key-tenant-b": Principal("service-b", "tenant-b", frozenset({"documents:read"}), "key-b"),
    "demo-key-readwrite": Principal("operator", "tenant-a", frozenset({"documents:read", "documents:write"}), "key-rw"),
}
RECORDS = {"doc-a": {"id": "doc-a", "tenant_id": "tenant-a", "title": "A"},
           "doc-b": {"id": "doc-b", "tenant_id": "tenant-b", "title": "B"}}


def create_app(keys: dict[str, Principal] | None = None) -> FastAPI:
    app = FastAPI(title="AP5 Tenant-Safe API")
    # Store only digests in lookup table, never the demo plaintext values.
    registry = {hashlib.sha256(raw.encode()).hexdigest(): principal
                for raw, principal in (keys or KEYS).items()}
    bearer = HTTPBearer(auto_error=False)

    async def current_principal(
        security_scopes: SecurityScopes,
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    ) -> Principal:
        if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(401, "Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
        digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
        principal = next((p for candidate, p in registry.items() if hmac.compare_digest(candidate, digest)), None)
        if principal is None:
            raise HTTPException(401, "Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
        if not set(security_scopes.scopes).issubset(principal.scopes):
            raise HTTPException(403, "Insufficient scope")
        return principal

    @app.get("/v1/me")
    async def me(principal: Principal = Depends(current_principal)):
        return {"subject": principal.subject, "tenant_id": principal.tenant_id,
                "scopes": sorted(principal.scopes), "key_id": principal.key_id}

    @app.get("/v1/documents/{document_id}")
    async def read_document(
        document_id: str,
        principal: Principal = Security(current_principal, scopes=["documents:read"]),
    ):
        # Production equivalent: SELECT ... WHERE id = :id AND tenant_id = :principal_tenant
        record = RECORDS.get(document_id)
        if record is None or record["tenant_id"] != principal.tenant_id:
            raise HTTPException(404, "Document not found")
        return {"id": record["id"], "title": record["title"]}

    @app.post("/v1/documents/{document_id}/reindex")
    async def reindex(
        document_id: str,
        principal: Principal = Security(current_principal, scopes=["documents:write"]),
    ):
        record = RECORDS.get(document_id)
        if record is None or record["tenant_id"] != principal.tenant_id:
            raise HTTPException(404, "Document not found")
        return {"document_id": document_id, "tenant_id": principal.tenant_id, "queued": True}

    return app


app = create_app()

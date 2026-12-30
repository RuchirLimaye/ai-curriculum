from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import sys
import uuid
import codecs
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, File, Header, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Base, Chunk, Document, IdempotencyRecord, Outbox, make_database

# DMP5 is a sibling course module. Allow DOCINGEST_SOURCE override for standalone deployments.
_default_docingest = Path(__file__).resolve().parents[3] / "05-data-engineering" / "05-document-processing" / "mini-project"
_docingest_path = Path(os.getenv("DOCINGEST_SOURCE", _default_docingest))
if _docingest_path.exists() and str(_docingest_path) not in sys.path:
    sys.path.insert(0, str(_docingest_path))

from docingest.chunk import chunk_document
from docingest.loaders import load as load_document
from docingest.pii import redact_pii

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
SUPPORTED = {".pdf", ".md", ".markdown", ".txt", ".html", ".htm"}
STREAM = "capstone:ingestion"
DEAD_STREAM = "capstone:dead"
GROUP = "capstone-workers"


class Principal(dict):
    @property
    def tenant_id(self) -> str:
        return self["tenant_id"]

    @property
    def scopes(self) -> set[str]:
        return set(self["scopes"])


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _safe_filename(value: str | None) -> str:
    name = (value or "document").replace("\\", "/").rsplit("/", 1)[-1]
    name = re.sub(r"[^\w.() -]", "_", name).strip(" .")
    return (name or "document")[:255]


def _validate_signature(suffix: str, prefix: bytes) -> bool:
    if suffix == ".pdf":
        return prefix.startswith(b"%PDF-")
    if suffix in {".html", ".htm"}:
        low = prefix.lower()
        return b"<html" in low or b"<!doctype html" in low
    if suffix in {".md", ".markdown", ".txt"}:
        try:
            codecs.getincrementaldecoder("utf-8")().decode(prefix, final=False)
            return True
        except UnicodeDecodeError:
            return False
    return False


def _clean_response(document: Document) -> dict[str, Any]:
    return {"document_id": document.id, "status": document.status,
            "status_url": f"/v1/documents/{document.id}",
            "events_url": f"/v1/documents/{document.id}/events"}


def create_app(*, database_url: str = "sqlite:///./capstone.db", redis_client=None,
               storage_dir: str | Path = "./private_uploads", api_keys: dict[str, dict[str, Any]] | None = None,
               create_schema: bool = False) -> FastAPI:
    if redis_client is None:
        from redis import Redis
        redis_client = Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)
    engine, session_factory = make_database(database_url)
    storage = Path(storage_dir).resolve()
    storage.mkdir(parents=True, exist_ok=True)
    raw_keys = api_keys or {os.getenv("CAPSTONE_API_KEY", "local-only-change-me"): {
        "tenant_id": "tenant-demo", "scopes": ["documents:read", "documents:write"], "key_id": "demo-key"}}
    key_registry = {hashlib.sha256(raw.encode()).hexdigest(): data for raw, data in raw_keys.items()}
    bearer = HTTPBearer(auto_error=False)
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if create_schema:
            Base.metadata.create_all(engine)  # tests/local lab only; production uses Alembic
        yield
        engine.dispose()
        close = getattr(redis_client, "close", None)
        if close:
            close()

    app = FastAPI(title="AP9 Secure Document Ingestion", version="1.0.0", lifespan=lifespan)
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.redis = redis_client
    app.state.storage = storage
    app.state.key_registry = key_registry

    def get_session(request: Request):
        with request.app.state.session_factory() as session:
            yield session

    def current_principal(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Principal:
        if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(401, "Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
        digest = hashlib.sha256(credentials.credentials.encode()).hexdigest()
        data = next((value for candidate, value in request.app.state.key_registry.items()
                     if hmac.compare_digest(candidate, digest)), None)
        if data is None:
            raise HTTPException(401, "Invalid authentication credentials", headers={"WWW-Authenticate": "Bearer"})
        return Principal(data)

    def require(principal: Principal, scope: str) -> None:
        if scope not in principal.scopes:
            raise HTTPException(403, "Insufficient scope")

    @app.post("/v1/documents", status_code=202)
    async def upload_document(
        request: Request,
        file: UploadFile = File(...),
        idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=8, max_length=200),
        principal: Principal = Depends(current_principal),
        session: Session = Depends(get_session),
    ):
        require(principal, "documents:write")
        display_name = _safe_filename(file.filename)
        suffix = Path(display_name).suffix.lower()
        if suffix not in SUPPORTED:
            raise HTTPException(415, "Unsupported file extension")
        storage_key = uuid.uuid4().hex
        temp_path = request.app.state.storage / f".{storage_key}.part"
        final_path = request.app.state.storage / f"{storage_key}{suffix}"
        digest = hashlib.sha256()
        prefix = bytearray()
        total = 0
        try:
            with temp_path.open("xb") as output:
                while chunk := await file.read(64 * 1024):
                    total += len(chunk)
                    if total > MAX_UPLOAD_BYTES:
                        raise HTTPException(413, "Upload exceeds size limit")
                    digest.update(chunk)
                    if len(prefix) < 512:
                        prefix.extend(chunk[:512 - len(prefix)])
                    output.write(chunk)
            if total == 0 or not _validate_signature(suffix, bytes(prefix)):
                raise HTTPException(415, "File extension and content do not match a supported type")
            content_hash = digest.hexdigest()
            request_hash = hashlib.sha256(f"{suffix}:{content_hash}".encode()).hexdigest()
            os.replace(temp_path, final_path)
            doc_id = str(uuid.uuid4())
            response_data: dict[str, Any] | None = None
            try:
                with session.begin():
                    prior = session.scalar(select(IdempotencyRecord).where(
                        IdempotencyRecord.tenant_id == principal.tenant_id,
                        IdempotencyRecord.key == idempotency_key))
                    if prior:
                        if prior.request_hash != request_hash:
                            raise HTTPException(409, "Idempotency key reused with different content")
                        response_data = json.loads(prior.response_json)
                    else:
                        title = Path(display_name).stem[:255] or "Untitled document"
                        document = Document(id=doc_id, tenant_id=principal.tenant_id, title=title,
                                            filename=display_name, storage_key=final_path.name,
                                            content_hash=content_hash, status="queued")
                        session.add(document)
                        session.add(Outbox(id=doc_id, document_id=doc_id, tenant_id=principal.tenant_id))
                        response_data = _clean_response(document)
                        session.add(IdempotencyRecord(tenant_id=principal.tenant_id, key=idempotency_key,
                                                      request_hash=request_hash,
                                                      response_json=json.dumps(response_data)))
            except IntegrityError as exc:
                raise HTTPException(409, "Idempotency key conflict") from exc
            if response_data is None:
                raise HTTPException(500, "Could not accept document")
            if response_data["document_id"] != doc_id:
                final_path.unlink(missing_ok=True)  # replayed request; remove duplicate temporary content
            return response_data
        except BaseException:
            temp_path.unlink(missing_ok=True)
            # Keep committed file only if matching newly-created document exists.
            if final_path.exists():
                with session_factory() as check:
                    stored = check.scalar(select(Document).where(Document.storage_key == final_path.name))
                if stored is None:
                    final_path.unlink(missing_ok=True)
            raise
        finally:
            await file.close()

    @app.get("/v1/documents/{document_id}")
    def get_document(document_id: str, principal: Principal = Depends(current_principal),
                     session: Session = Depends(get_session)):
        require(principal, "documents:read")
        row = session.scalar(select(Document).where(Document.id == document_id,
                                                    Document.tenant_id == principal.tenant_id))
        if row is None:
            raise HTTPException(404, "Document not found")
        return {**_clean_response(row), "title": row.title, "filename": row.filename,
                "error_code": row.error_code, "created_at": row.created_at.isoformat()}

    @app.get("/v1/documents/{document_id}/chunks")
    def get_chunks(document_id: str, principal: Principal = Depends(current_principal),
                   session: Session = Depends(get_session), limit: int = 100):
        require(principal, "documents:read")
        if not 1 <= limit <= 500:
            raise HTTPException(422, "limit must be between 1 and 500")
        doc = session.scalar(select(Document.id).where(Document.id == document_id,
                                                       Document.tenant_id == principal.tenant_id))
        if doc is None:
            raise HTTPException(404, "Document not found")
        rows = session.scalars(select(Chunk).where(Chunk.document_id == document_id,
                                                   Chunk.tenant_id == principal.tenant_id)
                               .order_by(Chunk.ordinal).limit(limit)).all()
        return {"items": [{"ordinal": c.ordinal, "page": c.page, "section_path": c.section_path,
                            "text": c.text, "embedding_text": c.embedding_text} for c in rows]}

    @app.get("/v1/documents/{document_id}/events")
    async def document_events(document_id: str, request: Request,
                              principal: Principal = Depends(current_principal)):
        require(principal, "documents:read")
        with session_factory() as session:
            exists = session.scalar(select(Document.id).where(Document.id == document_id,
                                                              Document.tenant_id == principal.tenant_id))
        if exists is None:
            raise HTTPException(404, "Document not found")

        async def event_stream():
            for _ in range(60):
                if await request.is_disconnected():
                    return
                with session_factory() as session:
                    row = session.scalar(select(Document).where(Document.id == document_id,
                                                                Document.tenant_id == principal.tenant_id))
                    status = row.status if row else "missing"
                    error = row.error_code if row else None
                payload = json.dumps({"document_id": document_id, "status": status, "error_code": error})
                yield f"event: status\ndata: {payload}\n\n"
                if status in {"indexed", "failed"}:
                    yield f"event: done\ndata: {payload}\n\n"
                    return
                import asyncio
                await asyncio.sleep(0.5)
            yield f"event: error\ndata: {json.dumps({'code': 'status_timeout'})}\n\n"
        return StreamingResponse(event_stream(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @app.get("/healthz")
    def health():
        return {"status": "alive"}

    return app


app = create_app(database_url=os.getenv("DATABASE_URL", "sqlite:///./capstone.db"),
                 storage_dir=os.getenv("UPLOAD_DIR", "./private_uploads"))

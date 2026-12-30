from __future__ import annotations

import base64
import binascii
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import APIRouter, FastAPI, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .models import (
    DocumentCreate, DocumentOut, DocumentPage, DocumentPatch, DocumentRepository,
    DocumentStatus, DuplicateSource, MemoryDocumentRepository, MissingDocument, Problem,
)


def encode_cursor(document_id: str) -> str:
    return base64.urlsafe_b64encode(document_id.encode()).decode().rstrip("=")


def decode_cursor(cursor: str | None) -> str | None:
    if cursor is None:
        return None
    try:
        return base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)).decode()
    except (ValueError, UnicodeDecodeError, binascii.Error):
        return "__invalid_cursor__"                         # returns an empty page, not an SQL fragment


def create_app(repository: DocumentRepository | None = None) -> FastAPI:
    repo = repository or MemoryDocumentRepository()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.ready = True
        yield
        app.state.ready = False

    app = FastAPI(title="Document Catalogue API", version="1.0.0", lifespan=lifespan)
    router = APIRouter(prefix="/v1", tags=["documents"])

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or uuid4().hex
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(MissingDocument)
    async def missing_handler(request: Request, exc: MissingDocument):
        problem = Problem(type="about:blank", title="Not found", status=404,
                          detail=f"Document {exc.document_id} was not found", request_id=request.state.request_id)
        return JSONResponse(status_code=404, content=problem.model_dump(exclude_none=True), media_type="application/problem+json")

    @app.exception_handler(DuplicateSource)
    async def duplicate_handler(request: Request, exc: DuplicateSource):
        problem = Problem(type="about:blank", title="Conflict", status=409,
                          detail="A document with this source URI already exists", request_id=request.state.request_id)
        return JSONResponse(status_code=409, content=problem.model_dump(exclude_none=True), media_type="application/problem+json")

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        errors = [{"field": ".".join(str(x) for x in e["loc"]), "code": e["type"], "message": e["msg"]}
                  for e in exc.errors()]
        problem = Problem(type="about:blank", title="Validation failed", status=422,
                          detail="Request contains invalid fields", request_id=request.state.request_id, errors=errors)
        return JSONResponse(status_code=422, content=problem.model_dump(exclude_none=True), media_type="application/problem+json")

    @app.get("/healthz", include_in_schema=False)
    def healthz():
        return {"status": "alive"}

    @app.get("/readyz", include_in_schema=False)
    def readyz(request: Request):
        if not getattr(request.app.state, "ready", False):
            return JSONResponse(status_code=503, content={"status": "not_ready"})
        return {"status": "ready"}

    @router.post("/documents", response_model=DocumentOut, status_code=201,
                 responses={409: {"model": Problem}, 422: {"model": Problem}})
    def create_document(payload: DocumentCreate):
        return repo.create(payload)

    @router.get("/documents", response_model=DocumentPage)
    def list_documents(
        status: DocumentStatus | None = None,
        limit: int = Query(20, ge=1, le=100),
        cursor: str | None = Query(None, max_length=256),
    ):
        rows = repo.list(status=status, after_id=decode_cursor(cursor), limit=limit)
        has_more = len(rows) > limit
        page = rows[:limit]
        return DocumentPage(items=page, next_cursor=encode_cursor(page[-1].id) if has_more and page else None,
                            has_more=has_more)

    @router.get("/documents/{document_id}", response_model=DocumentOut, responses={404: {"model": Problem}})
    def get_document(document_id: str):
        return repo.get(document_id)

    @router.patch("/documents/{document_id}", response_model=DocumentOut, responses={404: {"model": Problem}})
    def patch_document(document_id: str, payload: DocumentPatch):
        changes = payload.model_dump(exclude_unset=True)
        if not changes:
            from fastapi import HTTPException
            raise HTTPException(422, detail="At least one field must be provided")
        return repo.update(document_id, changes)

    @router.delete("/documents/{document_id}", status_code=204, responses={404: {"model": Problem}})
    def delete_document(document_id: str):
        if not repo.delete(document_id):
            raise MissingDocument(document_id)
        return Response(status_code=204)

    app.include_router(router)
    return app


app = create_app()

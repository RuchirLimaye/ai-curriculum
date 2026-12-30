from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from threading import RLock
from typing import Protocol
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class DocumentStatus(StrEnum):
    QUEUED = "queued"
    READY = "ready"
    FAILED = "failed"


class DocumentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=300)
    source_uri: HttpUrl
    doc_type: str = Field(default="note", min_length=1, max_length=50)
    metadata: dict[str, str] = Field(default_factory=dict)


class DocumentPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1, max_length=300)
    doc_type: str | None = Field(default=None, min_length=1, max_length=50)
    metadata: dict[str, str] | None = None


class DocumentOut(BaseModel):
    id: str
    title: str
    source_uri: HttpUrl
    doc_type: str
    metadata: dict[str, str]
    status: DocumentStatus
    created_at: datetime


class DocumentPage(BaseModel):
    items: list[DocumentOut]
    next_cursor: str | None
    has_more: bool


class Problem(BaseModel):
    type: str
    title: str
    status: int
    detail: str
    request_id: str | None = None
    errors: list[dict] | None = None


class DuplicateSource(Exception):
    def __init__(self, source_uri: str):
        self.source_uri = source_uri


class MissingDocument(Exception):
    def __init__(self, document_id: str):
        self.document_id = document_id


class DocumentRepository(Protocol):
    def create(self, payload: DocumentCreate) -> DocumentOut: ...
    def get(self, document_id: str) -> DocumentOut: ...
    def list(self, *, status: DocumentStatus | None, after_id: str | None, limit: int) -> list[DocumentOut]: ...
    def update(self, document_id: str, changes: dict) -> DocumentOut: ...
    def delete(self, document_id: str) -> bool: ...


class MemoryDocumentRepository:
    """Thread-safe, process-local repository for this learning project only."""

    def __init__(self) -> None:
        self._rows: dict[str, DocumentOut] = {}
        self._lock = RLock()

    def create(self, payload: DocumentCreate) -> DocumentOut:
        with self._lock:
            if any(str(d.source_uri) == str(payload.source_uri) for d in self._rows.values()):
                raise DuplicateSource(str(payload.source_uri))
            doc = DocumentOut(id=f"doc_{uuid4().hex[:12]}", title=payload.title.strip(),
                              source_uri=payload.source_uri, doc_type=payload.doc_type,
                              metadata=payload.metadata, status=DocumentStatus.QUEUED,
                              created_at=datetime.now(timezone.utc))
            self._rows[doc.id] = doc
            return doc

    def get(self, document_id: str) -> DocumentOut:
        with self._lock:
            if document_id not in self._rows:
                raise MissingDocument(document_id)
            return self._rows[document_id]

    def list(self, *, status: DocumentStatus | None, after_id: str | None, limit: int) -> list[DocumentOut]:
        with self._lock:
            rows = sorted(self._rows.values(), key=lambda d: d.id)
        if status:
            rows = [d for d in rows if d.status == status]
        if after_id:
            rows = [d for d in rows if d.id > after_id]
        return rows[:limit + 1]

    def update(self, document_id: str, changes: dict) -> DocumentOut:
        with self._lock:
            old = self.get(document_id)
            values = old.model_dump()
            values.update(changes)
            values["title"] = values["title"].strip() if values["title"] else values["title"]
            new = DocumentOut.model_validate(values)
            self._rows[document_id] = new
            return new

    def delete(self, document_id: str) -> bool:
        with self._lock:
            if document_id not in self._rows:
                return False
            del self._rows[document_id]
            return True

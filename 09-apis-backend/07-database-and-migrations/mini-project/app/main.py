from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
from typing import Generator

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import Base, Document, make_session_factory


class DocumentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_uri: HttpUrl
    title: str = Field(min_length=1, max_length=200)


def create_app(database_url: str = "sqlite:///./ap6.db") -> FastAPI:
    engine, session_factory = make_session_factory(database_url)
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # For this lab only. Production starts with `alembic upgrade head`.
        if database_url.startswith("sqlite://") and database_url.endswith(":memory:"):
            Base.metadata.create_all(engine)
        yield
        engine.dispose()

    app = FastAPI(title="AP6 SQLAlchemy Catalogue", lifespan=lifespan)
    app.state.engine = engine
    app.state.session_factory = session_factory

    def get_session() -> Generator[Session, None, None]:
        with session_factory() as session:
            yield session

    SessionDep = Depends(get_session)

    @app.post("/v1/documents", status_code=201)
    def create_document(payload: DocumentIn, session: Session = SessionDep):
        document = Document(id=str(uuid.uuid4()), tenant_id="tenant-demo",
                            source_uri=str(payload.source_uri), title=payload.title)
        try:
            with session.begin():
                session.add(document)
                session.flush()
        except IntegrityError as exc:
            raise HTTPException(409, "A document with this source already exists") from exc
        return {"id": document.id, "title": document.title, "source_uri": document.source_uri,
                "status": document.status, "created_at": document.created_at.isoformat()}

    @app.get("/v1/documents/{document_id}")
    def get_document(document_id: str, session: Session = SessionDep):
        row = session.query(Document).filter_by(id=document_id, tenant_id="tenant-demo").one_or_none()
        if row is None:
            raise HTTPException(404, "Document not found")
        return {"id": row.id, "title": row.title, "source_uri": row.source_uri, "status": row.status}

    @app.get("/healthz")
    def health():
        return {"status": "alive"}

    return app


app = create_app()

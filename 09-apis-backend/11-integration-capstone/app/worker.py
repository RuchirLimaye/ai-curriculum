from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from redis import Redis
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.db import Chunk, Document, Outbox

STREAM = "capstone:ingestion"
DEAD_STREAM = "capstone:dead"
GROUP = "capstone-workers"


def _now():
    return datetime.now(timezone.utc)


def dispatch_outbox(session_factory: sessionmaker, redis: Redis, limit: int = 100) -> int:
    """Publish committed outbox rows; duplicate publishes are safe because worker is idempotent."""
    count = 0
    with session_factory() as session:
        rows = session.scalars(select(Outbox).where(Outbox.published_at.is_(None)).order_by(Outbox.created_at).limit(limit)).all()
        for row in rows:
            redis.xadd(STREAM, {"job_id": row.id, "document_id": row.document_id, "tenant_id": row.tenant_id})
            row.published_at = _now()
            count += 1
        session.commit()
    return count


def ensure_group(redis: Redis) -> None:
    try:
        redis.xgroup_create(STREAM, GROUP, id="0", mkstream=True)
    except Exception as exc:
        if "BUSYGROUP" not in str(exc):
            raise


def process_one(session_factory: sessionmaker, redis: Redis, storage_dir: str, *, consumer: str = "worker-1",
                max_attempts: int = 3) -> bool:
    """Process one message; DMP5 parser/chunker run outside the DB transaction."""
    parser_source = Path(os.getenv("DOCINGEST_SOURCE", Path(__file__).resolve().parents[3] /
                                   "05-data-engineering" / "05-document-processing" / "mini-project"))
    if parser_source.exists() and str(parser_source) not in sys.path:
        sys.path.insert(0, str(parser_source))
    from docingest.chunk import chunk_document
    from docingest.loaders import load
    from docingest.pii import redact_pii

    ensure_group(redis)
    batches = redis.xreadgroup(GROUP, consumer, {STREAM: ">"}, count=1, block=1)
    if not batches:
        return False
    stream, messages = batches[0]
    message_id, data = messages[0]
    document_id, tenant_id = data["document_id"], data["tenant_id"]
    attempts = redis.hincrby(f"attempts:{document_id}", "count", 1)
    with session_factory() as session:
        doc = session.scalar(select(Document).where(Document.id == document_id, Document.tenant_id == tenant_id))
        if doc is None or doc.status == "indexed":
            redis.xack(stream, GROUP, message_id)
            return True
        doc.status = "processing"
        doc.updated_at = _now()
        storage_path = f"{storage_dir}/{doc.storage_key}"
        title = doc.title
        session.commit()

    try:
        parsed = load(storage_path)
        safe_pages = []
        pii_counts: dict[str, int] = {}
        for page, text in parsed.pages:
            redacted, counts = redact_pii(text)
            safe_pages.append((page, redacted))
            for kind, count in counts.items():
                pii_counts[kind] = pii_counts.get(kind, 0) + count
        chunks = chunk_document(document_id, safe_pages)
        with session_factory() as session:
            with session.begin():
                doc = session.scalar(select(Document).where(Document.id == document_id,
                                                              Document.tenant_id == tenant_id))
                if doc is None:
                    raise ValueError("document missing")
                session.query(Chunk).filter_by(document_id=document_id, tenant_id=tenant_id).delete()
                for chunk in chunks:
                    session.add(Chunk(tenant_id=tenant_id, document_id=document_id, ordinal=chunk.ordinal,
                                      page=chunk.page, section_path=" > ".join(chunk.section_path), text=chunk.text,
                                      embedding_text=chunk.embedding_text(parsed.title),
                                      metadata_json=json.dumps(chunk.metadata)))
                doc.title = parsed.title or title
                doc.pii_counts = json.dumps(pii_counts)
                doc.status = "indexed"
                doc.error_code = None
                doc.updated_at = _now()
        redis.xack(stream, GROUP, message_id)
    except Exception:
        if attempts >= max_attempts:
            with session_factory() as session:
                doc = session.get(Document, document_id)
                if doc:
                    doc.status = "failed"
                    doc.error_code = "processing_failed"
                    doc.updated_at = _now()
                    session.commit()
            redis.xadd(DEAD_STREAM, {"job_id": document_id, "reason": "max_attempts", "attempts": str(attempts)})
            redis.xack(stream, GROUP, message_id)
        else:
            with session_factory() as session:
                doc = session.get(Document, document_id)
                if doc:
                    doc.status = "queued"
                    doc.updated_at = _now()
                    session.commit()
            redis.xadd(stream, {"job_id": document_id, "document_id": document_id, "tenant_id": tenant_id})
            redis.xack(stream, GROUP, message_id)
    return True


def run_worker() -> None:
    from redis import Redis
    from app.db import make_database

    database_url = os.getenv("DATABASE_URL", "sqlite:///./capstone.db")
    engine, session_factory = make_database(database_url)
    redis = Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)
    storage_dir = os.getenv("UPLOAD_DIR", "./private_uploads")
    consumer = os.getenv("WORKER_NAME", f"worker-{os.getpid()}")
    try:
        while True:
            dispatch_outbox(session_factory, redis)
            if not process_one(session_factory, redis, storage_dir, consumer=consumer):
                time.sleep(0.25)
    except KeyboardInterrupt:
        pass
    finally:
        redis.close()
        engine.dispose()


if __name__ == "__main__":
    run_worker()

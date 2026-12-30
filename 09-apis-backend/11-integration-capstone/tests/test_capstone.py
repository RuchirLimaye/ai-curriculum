from pathlib import Path

import fakeredis
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from fpdf import FPDF

from app.main import create_app
from app.worker import dispatch_outbox, process_one


def pdf_bytes(text: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 8, text)
    return bytes(pdf.output())


@pytest.fixture
def capstone(tmp_path):
    redis = fakeredis.FakeRedis(decode_responses=True)
    keys = {
        "secret-tenant-a": {"tenant_id": "tenant-a", "scopes": ["documents:read", "documents:write"], "key_id": "a"},
        "secret-tenant-b": {"tenant_id": "tenant-b", "scopes": ["documents:read", "documents:write"], "key_id": "b"},
        "read-only": {"tenant_id": "tenant-a", "scopes": ["documents:read"], "key_id": "ro"},
    }
    app = create_app(database_url="sqlite:///:memory:", redis_client=redis,
                     storage_dir=tmp_path / "private", api_keys=keys, create_schema=True)
    with TestClient(app) as client:
        yield client, redis


def auth(key="secret-tenant-a"):
    return {"Authorization": f"Bearer {key}"}


def upload(client, data=None, key="idem-key-0001", filename="policy.pdf"):
    data = data if data is not None else pdf_bytes("## Warranty\nContact jane.doe@example.test for help")
    return client.post("/v1/documents", headers={**auth(), "Idempotency-Key": key},
                       files={"file": (filename, data, "application/pdf")})


def test_auth_validation_and_tenant_isolation(capstone):
    client, _ = capstone
    unauth = client.get("/v1/documents/random")
    assert unauth.status_code == 401 and unauth.headers["www-authenticate"] == "Bearer"
    created = upload(client)
    assert created.status_code == 202
    document_id = created.json()["document_id"]
    assert client.get(f"/v1/documents/{document_id}", headers=auth("secret-tenant-a")).status_code == 200
    assert client.get(f"/v1/documents/{document_id}", headers=auth("secret-tenant-b")).status_code == 404
    assert client.get(f"/v1/documents/{document_id}", headers=auth("read-only")).status_code == 200


def test_idempotent_upload_replay_and_payload_conflict(capstone):
    client, _ = capstone
    first = upload(client, key="same-key-0001")
    replay = upload(client, key="same-key-0001")
    changed = upload(client, data=pdf_bytes("different content"), key="same-key-0001")
    assert first.status_code == replay.status_code == 202
    assert first.json()["document_id"] == replay.json()["document_id"]
    assert changed.status_code == 409
    private_files = list((Path(client.app.state.storage)).glob("*"))
    assert len(private_files) == 1


def test_upload_rejects_bad_signature_and_unsupported_extension(capstone):
    client, _ = capstone
    bad = upload(client, data=b"not a PDF", key="bad-signature-1")
    unsupported = upload(client, data=b"hello", key="bad-extension-1", filename="archive.exe")
    assert bad.status_code == 415 and unsupported.status_code == 415
    assert list(Path(client.app.state.storage).iterdir()) == []


def test_outbox_worker_parses_redacts_chunks_and_emits_sse(capstone):
    client, redis = capstone
    created = upload(client, key="pipeline-key-1")
    document_id = created.json()["document_id"]
    assert dispatch_outbox(client.app.state.session_factory, redis) == 1
    assert process_one(client.app.state.session_factory, redis, str(client.app.state.storage)) is True
    status = client.get(f"/v1/documents/{document_id}", headers=auth())
    assert status.status_code == 200 and status.json()["status"] == "indexed"
    chunks = client.get(f"/v1/documents/{document_id}/chunks", headers=auth()).json()["items"]
    assert chunks and "jane.doe@example.test" not in " ".join(c["text"] for c in chunks)
    assert any("[EMAIL]" in c["text"] for c in chunks)
    events = client.get(f"/v1/documents/{document_id}/events", headers=auth())
    assert events.headers["content-type"].startswith("text/event-stream")
    assert "event: done" in events.text and '"status": "indexed"' in events.text


def test_worker_duplicate_delivery_is_idempotent(capstone):
    client, redis = capstone
    document_id = upload(client, key="pipeline-key-2").json()["document_id"]
    dispatch_outbox(client.app.state.session_factory, redis)
    process_one(client.app.state.session_factory, redis, str(client.app.state.storage))
    # Re-publish a duplicate job event after the document is already indexed.
    redis.xadd("capstone:ingestion", {"job_id": document_id, "document_id": document_id, "tenant_id": "tenant-a"})
    assert process_one(client.app.state.session_factory, redis, str(client.app.state.storage))
    rows = client.get(f"/v1/documents/{document_id}/chunks", headers=auth()).json()["items"]
    assert rows and len({row["ordinal"] for row in rows}) == len(rows)


def test_poison_document_retries_then_enters_dead_letter(capstone):
    client, redis = capstone
    document_id = upload(client, key="poison-key-0001").json()["document_id"]
    dispatch_outbox(client.app.state.session_factory, redis)
    stored_file = next(Path(client.app.state.storage).iterdir())
    stored_file.write_bytes(b"not a PDF")
    for _ in range(3):
        assert process_one(client.app.state.session_factory, redis, str(client.app.state.storage), max_attempts=3)
    assert client.get(f"/v1/documents/{document_id}", headers=auth()).json()["status"] == "failed"
    assert len(redis.xrange("capstone:dead")) == 1


def test_scope_denial_and_private_error_contract(capstone):
    client, _ = capstone
    response = client.post("/v1/documents", headers={**auth("read-only"), "Idempotency-Key": "no-write-key"},
                           files={"file": ("x.pdf", pdf_bytes("safe"), "application/pdf")})
    assert response.status_code == 403
    assert "secret-tenant" not in response.text


def test_alembic_upgrade_creates_capstone_schema(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'capstone-migration.db'}")
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{tmp_path / 'capstone-migration.db'}")
    command.upgrade(config, "head")
    from sqlalchemy import create_engine, inspect
    engine = create_engine(f"sqlite:///{tmp_path / 'capstone-migration.db'}")
    assert {"documents", "chunks", "outbox", "idempotency_records", "alembic_version"}.issubset(
        set(inspect(engine).get_table_names()))
    engine.dispose()

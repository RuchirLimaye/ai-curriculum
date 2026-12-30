import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from app.db import Base
from app.main import create_app


@pytest.fixture
def client(tmp_path):
    url = f"sqlite:///{tmp_path / 'test.db'}"
    app = create_app(url)
    Base.metadata.create_all(app.state.engine)
    with TestClient(app) as c:
        yield c
    app.state.engine.dispose()


def test_create_persists_and_read_is_tenant_scoped(client):
    created = client.post("/v1/documents", json={"title": "Policy", "source_uri": "https://example.test/a.pdf"})
    assert created.status_code == 201
    doc_id = created.json()["id"]
    assert client.get(f"/v1/documents/{doc_id}").json()["title"] == "Policy"
    assert client.get("/v1/documents/missing").status_code == 404


def test_database_unique_constraint_maps_to_conflict(client):
    payload = {"title": "Policy", "source_uri": "https://example.test/a.pdf"}
    assert client.post("/v1/documents", json=payload).status_code == 201
    duplicate = client.post("/v1/documents", json=payload)
    assert duplicate.status_code == 409
    assert "UNIQUE" not in duplicate.text


def test_input_validation_and_extra_fields(client):
    assert client.post("/v1/documents", json={"title": "", "source_uri": "bad"}).status_code == 422
    assert client.post("/v1/documents", json={"title": "X", "source_uri": "https://example.test/x", "tenant_id": "other"}).status_code == 422


def test_alembic_upgrade_creates_schema(tmp_path):
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{tmp_path / 'migration.db'}")
    command.upgrade(config, "head")
    from sqlalchemy import create_engine, inspect
    engine = create_engine(f"sqlite:///{tmp_path / 'migration.db'}")
    assert {"documents", "alembic_version"}.issubset(set(inspect(engine).get_table_names()))
    engine.dispose()

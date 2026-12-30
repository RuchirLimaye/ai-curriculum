from fastapi.testclient import TestClient
from app.main import create_app


def headers(key):
    return {"Authorization": f"Bearer {key}"}


def test_missing_or_invalid_key_is_401():
    with TestClient(create_app()) as client:
        assert client.get("/v1/me").status_code == 401
        bad = client.get("/v1/me", headers=headers("wrong"))
        assert bad.status_code == 401 and bad.headers["www-authenticate"] == "Bearer"
        assert "wrong" not in bad.text


def test_principal_response_never_echoes_key():
    with TestClient(create_app()) as client:
        response = client.get("/v1/me", headers=headers("demo-key-tenant-a"))
    assert response.status_code == 200
    assert response.json()["tenant_id"] == "tenant-a"
    assert "demo-key" not in response.text


def test_tenant_filter_hides_other_tenant_record():
    with TestClient(create_app()) as client:
        own = client.get("/v1/documents/doc-a", headers=headers("demo-key-tenant-a"))
        foreign = client.get("/v1/documents/doc-b", headers=headers("demo-key-tenant-a"))
    assert own.status_code == 200
    assert foreign.status_code == 404


def test_scope_denied_without_write_permission():
    with TestClient(create_app()) as client:
        response = client.post("/v1/documents/doc-a/reindex", headers=headers("demo-key-tenant-a"))
    assert response.status_code == 403


def test_write_scope_still_requires_tenant_ownership():
    with TestClient(create_app()) as client:
        own = client.post("/v1/documents/doc-a/reindex", headers=headers("demo-key-readwrite"))
        foreign = client.post("/v1/documents/doc-b/reindex", headers=headers("demo-key-readwrite"))
    assert own.status_code == 200 and own.json()["queued"]
    assert foreign.status_code == 404

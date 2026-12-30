from fastapi.testclient import TestClient

from app.main import create_app
from app.models import MemoryDocumentRepository


def create(client, title="Policy", uri="https://files.test/policy.pdf"):
    return client.post("/v1/documents", json={"title": title, "source_uri": uri})


def test_create_read_and_output_schema():
    repo = MemoryDocumentRepository()
    with TestClient(create_app(repo)) as c:
        r = create(c)
        assert r.status_code == 201
        body = r.json()
        assert body["title"] == "Policy" and body["status"] == "queued"
        assert body["id"].startswith("doc_") and "created_at" in body
        assert "tenant_id" not in body and "file_hash" not in body
        got = c.get("/v1/documents/" + body["id"])
        assert got.status_code == 200 and got.json()["id"] == body["id"]


def test_validation_errors_use_problem_shape_and_request_id():
    with TestClient(create_app()) as c:
        r = c.post("/v1/documents", json={"title": "", "source_uri": "not a uri"}, headers={"X-Request-ID": "req-test"})
        assert r.status_code == 422 and r.headers["content-type"].startswith("application/problem+json")
        data = r.json()
        assert data["status"] == 422 and data["request_id"] == "req-test" and data["errors"]
        assert r.headers["x-request-id"] == "req-test"


def test_duplicate_source_conflict():
    with TestClient(create_app()) as c:
        assert create(c).status_code == 201
        r = create(c)
        assert r.status_code == 409 and r.json()["title"] == "Conflict"


def test_get_missing_problem_details():
    with TestClient(create_app()) as c:
        r = c.get("/v1/documents/absent")
        assert r.status_code == 404 and r.json()["status"] == 404
        assert r.headers["x-request-id"]


def test_cursor_pagination_and_filter():
    repo = MemoryDocumentRepository()
    with TestClient(create_app(repo)) as c:
        for i in range(5):
            r = c.post("/v1/documents", json={"title": f"P{i}", "source_uri": f"https://files.test/{i}.pdf",
                                               "doc_type": "policy" if i % 2 == 0 else "note"})
            assert r.status_code == 201
        page1 = c.get("/v1/documents?limit=2").json()
        assert len(page1["items"]) == 2 and page1["has_more"]
        page2 = c.get("/v1/documents", params={"limit": 2, "cursor": page1["next_cursor"]}).json()
        ids = [x["id"] for x in page1["items"] + page2["items"]]
        assert len(ids) == len(set(ids)) == 4
        assert len(c.get("/v1/documents?status=queued&limit=100").json()["items"]) == 5
        assert c.get("/v1/documents?limit=101").status_code == 422


def test_patch_only_supplied_fields_and_empty_rejected():
    with TestClient(create_app()) as c:
        doc = create(c).json()
        r = c.patch(f"/v1/documents/{doc['id']}", json={"title": "  Updated title  "})
        assert r.status_code == 200 and r.json()["title"] == "Updated title"
        assert r.json()["doc_type"] == "note"
        assert c.patch(f"/v1/documents/{doc['id']}", json={}).status_code == 422
        assert c.patch(f"/v1/documents/{doc['id']}", json={"password_hash": "x"}).status_code == 422


def test_delete_is_idempotent_by_documented_404_policy():
    with TestClient(create_app()) as c:
        doc = create(c).json()
        assert c.delete(f"/v1/documents/{doc['id']}").status_code == 204
        assert c.delete(f"/v1/documents/{doc['id']}").status_code == 404


def test_health_and_readiness_with_lifespan():
    app = create_app()
    assert not getattr(app.state, "ready", False)
    with TestClient(app) as c:
        assert c.get("/healthz").json() == {"status": "alive"}
        assert c.get("/readyz").json() == {"status": "ready"}
    assert app.state.ready is False


def test_repository_dependency_isolation():
    with TestClient(create_app(MemoryDocumentRepository())) as a, TestClient(create_app(MemoryDocumentRepository())) as b:
        created = create(a).json()
        assert a.get(f"/v1/documents/{created['id']}").status_code == 200
        assert b.get(f"/v1/documents/{created['id']}").status_code == 404


def test_openapi_and_docs_routes():
    with TestClient(create_app()) as c:
        schema = c.get("/openapi.json").json()
        assert "/v1/documents" in schema["paths"]
        assert "/v1/documents/{document_id}" in schema["paths"]
        assert c.get("/docs").status_code == 200

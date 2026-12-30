from fastapi.testclient import TestClient
from app.main import create_app


def test_sse_event_order_and_headers():
    with TestClient(create_app()) as client:
        response = client.get("/v1/generate", params={"prompt": "test"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    body = response.text
    assert body.index("event: meta") < body.index("event: token") < body.index("event: done")
    assert response.headers["x-accel-buffering"] == "no"


def test_upload_accepts_pdf_and_hides_original_name(tmp_path):
    with TestClient(create_app(tmp_path)) as client:
        response = client.post("/v1/uploads", files={"file": ("../../secret.pdf", b"%PDF-1.7\nbody", "application/pdf")})
    assert response.status_code == 201
    data = response.json()
    assert data["media_type"] == "pdf" and data["size_bytes"] > 0
    stored = list((tmp_path / "ap4-private-uploads").iterdir())
    assert len(stored) == 1 and "secret" not in stored[0].name and stored[0].suffix == ".pdf"


def test_upload_rejects_spoofed_signature(tmp_path):
    with TestClient(create_app(tmp_path)) as client:
        response = client.post("/v1/uploads", files={"file": ("x.pdf", b"not a pdf", "application/pdf")})
    assert response.status_code == 415
    assert list((tmp_path / "ap4-private-uploads").iterdir()) == []


def test_upload_rejects_oversized_content(tmp_path):
    with TestClient(create_app(tmp_path)) as client:
        response = client.post("/v1/uploads", files={"file": ("large.png", b"\x89PNG\r\n\x1a\n" + b"x" * (1024 * 1024), "image/png")})
    assert response.status_code == 413
    assert list((tmp_path / "ap4-private-uploads").iterdir()) == []

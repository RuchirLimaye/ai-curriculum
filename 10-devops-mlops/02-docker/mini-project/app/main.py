from __future__ import annotations

import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


def get_config() -> dict[str, Any]:
    return {
        "app_env": os.getenv("APP_ENV", "development"),
        "redis_url": os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        "max_text_chars": int(os.getenv("MAX_TEXT_CHARS", "2000")),
        "port": int(os.getenv("PORT", "8000")),
    }


def predict_sentiment(text: str, *, max_chars: int = 2000) -> dict[str, Any]:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Field 'text' must be a non-empty string")
    if len(cleaned) > max_chars:
        raise ValueError(f"Field 'text' exceeds max length of {max_chars} chars")

    lowered = cleaned.lower()
    positive_words = ("good", "great", "fast", "clean", "love", "awesome")
    negative_words = ("bad", "slow", "broken", "fail", "crash", "error")
    pos = sum(1 for w in positive_words if w in lowered)
    neg = sum(1 for w in negative_words if w in lowered)
    label = "positive" if pos > neg else ("negative" if neg > pos else "neutral")
    return {"label": label, "char_count": len(cleaned)}


def handle_healthz() -> tuple[int, dict[str, str]]:
    return HTTPStatus.OK, {"status": "ok"}


def handle_readyz() -> tuple[int, dict[str, str]]:
    cfg = get_config()
    return HTTPStatus.OK, {"status": "ready", "env": cfg["app_env"]}


def handle_predict(payload: Any) -> tuple[int, dict[str, Any]]:
    if not isinstance(payload, dict) or not isinstance(payload.get("text"), str):
        return HTTPStatus.BAD_REQUEST, {"error": "Expected JSON object with string field 'text'"}
    cfg = get_config()
    try:
        result = predict_sentiment(payload["text"], max_chars=cfg["max_text_chars"])
        return HTTPStatus.OK, result
    except ValueError as exc:
        return HTTPStatus.BAD_REQUEST, {"error": str(exc)}


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, body: dict[str, Any]) -> None:
        raw = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/healthz":
            status, body = handle_healthz()
            self._send_json(status, body)
        elif self.path == "/readyz":
            status, body = handle_readyz()
            self._send_json(status, body)
        else:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/v1/predict":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        if length > 64_000:
            self._send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "payload too large"})
            return
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid JSON"})
            return
        status, body = handle_predict(payload)
        self._send_json(status, body)


def create_stdlib_server(host: str = "127.0.0.1", port: int = 0) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), _Handler)


try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel, Field

    class PredictIn(BaseModel):
        text: str = Field(min_length=1, max_length=2000)

    app = FastAPI(title="Dockerized ML Lab API", version="0.1.0")

    @app.get("/healthz")
    def fastapi_healthz() -> dict[str, str]:
        return handle_healthz()[1]

    @app.get("/readyz")
    def fastapi_readyz() -> dict[str, str]:
        return handle_readyz()[1]

    @app.post("/v1/predict")
    def fastapi_predict(body: PredictIn) -> dict[str, Any]:
        status, res = handle_predict({"text": body.text})
        if status != HTTPStatus.OK:
            raise HTTPException(status_code=status, detail=res["error"])
        return res

except ImportError:
    app = None  # FastAPI is optional for local stdlib tests


if __name__ == "__main__":
    cfg = get_config()
    server = create_stdlib_server("0.0.0.0", cfg["port"])
    server.serve_forever()

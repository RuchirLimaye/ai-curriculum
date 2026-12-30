from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from app.main import create_stdlib_server

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestContainerAppHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_stdlib_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _request(self, method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"} if data is not None else {}
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", data=data, headers=headers, method=method
        )
        try:
            with urllib.request.urlopen(req, timeout=2) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_health_and_ready_probes(self) -> None:
        status, body = self._request("GET", "/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"status": "ok"})

        status, body = self._request("GET", "/readyz")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ready")

    def test_predict_positive_and_negative(self) -> None:
        status, body = self._request("POST", "/v1/predict", {"text": "Fast and clean build"})
        self.assertEqual(status, 200)
        self.assertEqual(body["label"], "positive")

        status, body = self._request("POST", "/v1/predict", {"text": "Broken slow error"})
        self.assertEqual(status, 200)
        self.assertEqual(body["label"], "negative")

    def test_predict_rejects_empty_or_oversized_text(self) -> None:
        status, _ = self._request("POST", "/v1/predict", {"text": "   "})
        self.assertEqual(status, 400)

        status, _ = self._request("POST", "/v1/predict", {"text": "x" * 2001})
        self.assertEqual(status, 400)


class TestDockerArtifactsInvariants(unittest.TestCase):
    def test_dockerfile_security_and_multistage(self) -> None:
        df = (PROJECT_ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("AS builder", df)
        self.assertIn("AS runtime", df)
        self.assertIn("USER appuser", df)
        self.assertIn("HEALTHCHECK", df)
        self.assertIn("--no-cache-dir", df)
        self.assertNotIn(":latest", df)

    def test_dockerignore_excludes_secrets_and_venv(self) -> None:
        ignore = (PROJECT_ROOT / ".dockerignore").read_text(encoding="utf-8")
        for entry in (".env", ".venv/", ".git/", "__pycache__/"):
            self.assertIn(entry, ignore)

    def test_compose_binds_localhost_and_uses_healthcheck(self) -> None:
        compose = (PROJECT_ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn("127.0.0.1:8000:8000", compose)
        self.assertIn("condition: service_healthy", compose)
        self.assertIn("redis://redis:6379", compose)
        self.assertIn("limits:", compose)


if __name__ == "__main__":
    unittest.main()

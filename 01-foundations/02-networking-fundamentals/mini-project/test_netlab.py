"""Tests: run with  python -m unittest -v  (from the mini-project directory)."""
from __future__ import annotations

import json
import socket
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

from http_client import request
from http_server import HttpServer


def raw_exchange(port: int, payload: bytes) -> bytes:
    with socket.create_connection(("127.0.0.1", port), timeout=3) as s:
        s.sendall(payload)
        out = b""
        while chunk := s.recv(4096):
            out += chunk
    return out


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        public = Path(cls.tmp.name) / "public"
        public.mkdir()
        (public / "hello.txt").write_text("hi from static")
        (Path(cls.tmp.name) / "secret.txt").write_text("top secret")
        cls.server = HttpServer("127.0.0.1", 0, public)  # port 0 = OS picks a free port
        cls.port = cls.server.port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.thread.join(timeout=2)
        cls.tmp.cleanup()

    def get(self, path: str, method: str = "GET", data: str | None = None):
        return request(method, self.base + path, data, show_request=False)

    def test_health(self) -> None:
        status, headers, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})
        self.assertEqual(headers["content-type"], "application/json")
        self.assertEqual(int(headers["content-length"]), len(body))

    def test_echo_query(self) -> None:
        status, _, body = self.get("/echo?msg=hello%20world")
        self.assertEqual((status, body), (200, b"hello world"))

    def test_404(self) -> None:
        self.assertEqual(self.get("/nope")[0], 404)

    def test_405_has_allow_header(self) -> None:
        status, headers, _ = self.get("/health", method="POST", data="{}")
        self.assertEqual(status, 405)
        self.assertIn("GET", headers["allow"])

    def test_post_json(self) -> None:
        status, _, body = self.get("/json", method="POST", data='{"b": 2, "a": 1}')
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["keys"], ["a", "b"])

    def test_invalid_json_is_400(self) -> None:
        self.assertEqual(self.get("/json", method="POST", data="{not json")[0], 400)

    def test_head_has_no_body(self) -> None:
        raw = raw_exchange(self.port, b"HEAD /health HTTP/1.1\r\nHost: x\r\n\r\n")
        head, _, body = raw.partition(b"\r\n\r\n")
        self.assertTrue(head.startswith(b"HTTP/1.1 200"))
        self.assertEqual(body, b"")

    def test_malformed_request_line_is_400(self) -> None:
        raw = raw_exchange(self.port, b"GARBAGE\r\n\r\n")
        self.assertTrue(raw.startswith(b"HTTP/1.1 400"))

    def test_static_file(self) -> None:
        status, headers, body = self.get("/static/hello.txt")
        self.assertEqual((status, body), (200, b"hi from static"))
        self.assertTrue(headers["content-type"].startswith("text/plain"))

    def test_path_traversal_blocked(self) -> None:
        raw = raw_exchange(self.port, b"GET /static/../secret.txt HTTP/1.1\r\nHost: x\r\n\r\n")
        self.assertTrue(raw.startswith(b"HTTP/1.1 404"))
        self.assertNotIn(b"top secret", raw)
        raw = raw_exchange(self.port, b"GET /static/%2e%2e/secret.txt HTTP/1.1\r\nHost: x\r\n\r\n")
        self.assertNotIn(b"top secret", raw)

    def test_concurrent_requests_overlap(self) -> None:
        start = time.perf_counter()
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.get("/slow?ms=300")[0], range(4)))
        elapsed = time.perf_counter() - start
        self.assertEqual(results, [200] * 4)
        self.assertLess(elapsed, 0.9)  # serial would take >= 1.2 s


if __name__ == "__main__":
    unittest.main()

"""Tiny HTTP/1.1 server built directly on TCP sockets (for learning, not production).

Run:  python http_server.py --port 8080
Try:  curl -v http://127.0.0.1:8080/health
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import socket
import threading
import time
from dataclasses import dataclass, field
from email.utils import formatdate
from pathlib import Path
from typing import Callable
from urllib.parse import parse_qs, unquote, urlsplit

MAX_HEADER_BYTES = 16 * 1024
MAX_BODY_BYTES = 1024 * 1024
READ_TIMEOUT_S = 5.0

REASONS = {
    200: "OK",
    400: "Bad Request",
    404: "Not Found",
    405: "Method Not Allowed",
    408: "Request Timeout",
    413: "Payload Too Large",
    500: "Internal Server Error",
}


class HttpError(Exception):
    def __init__(self, status: int, message: str = "") -> None:
        super().__init__(message or REASONS.get(status, "error"))
        self.status = status


@dataclass
class Request:
    method: str
    target: str
    version: str
    path: str
    query: dict[str, list[str]]
    headers: dict[str, str]
    body: bytes = b""


@dataclass
class Response:
    status: int = 200
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes = b""


def text(body: str, status: int = 200) -> Response:
    return Response(status, {"Content-Type": "text/plain; charset=utf-8"}, body.encode())


def json_response(obj: object, status: int = 200) -> Response:
    return Response(status, {"Content-Type": "application/json"}, json.dumps(obj).encode())


def read_request(conn: socket.socket) -> Request | None:
    """Parse one request from the socket. Returns None if the client sent nothing."""
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = conn.recv(4096)
        if not chunk:
            if not buf:
                return None
            raise HttpError(400, "connection closed mid-request")
        buf += chunk
        if len(buf) > MAX_HEADER_BYTES:
            raise HttpError(400, "headers too large")

    head, _, rest = buf.partition(b"\r\n\r\n")
    lines = head.decode("iso-8859-1").split("\r\n")
    try:
        method, target, version = lines[0].split(" ")
    except ValueError:
        raise HttpError(400, "malformed request line") from None
    if not version.startswith("HTTP/1."):
        raise HttpError(400, "unsupported HTTP version")

    headers: dict[str, str] = {}
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if not sep or not name.strip():
            raise HttpError(400, "malformed header")
        headers[name.strip().lower()] = value.strip()

    try:
        length = int(headers.get("content-length", "0"))
    except ValueError:
        raise HttpError(400, "bad Content-Length") from None
    if length < 0:
        raise HttpError(400, "bad Content-Length")
    if length > MAX_BODY_BYTES:
        raise HttpError(413)

    body = rest
    while len(body) < length:
        chunk = conn.recv(min(4096, length - len(body)))
        if not chunk:
            raise HttpError(400, "connection closed mid-body")
        body += chunk

    parts = urlsplit(target)
    return Request(method, target, version, parts.path, parse_qs(parts.query), headers, body[:length])


def serialize(resp: Response, head_only: bool = False) -> bytes:
    reason = REASONS.get(resp.status, "Unknown")
    headers = {
        "Date": formatdate(usegmt=True),
        "Server": "netlab/1.0",
        "Content-Length": str(len(resp.body)),
        "Connection": "close",
        **resp.headers,
    }
    lines = [f"HTTP/1.1 {resp.status} {reason}"] + [f"{k}: {v}" for k, v in headers.items()]
    raw = ("\r\n".join(lines) + "\r\n\r\n").encode("iso-8859-1")
    return raw if head_only else raw + resp.body


Handler = Callable[[Request], Response]


class HttpServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 8080, public_dir: str | Path = "public") -> None:
        self.public_dir = Path(public_dir).resolve()
        self.routes: dict[tuple[str, str], Handler] = {}
        self._register_routes()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((host, port))
        self.sock.listen(128)
        self.host, self.port = self.sock.getsockname()[:2]
        self._stop = threading.Event()

    # ----- routes -----
    def _register_routes(self) -> None:
        self.routes[("GET", "/")] = self.index
        self.routes[("GET", "/health")] = lambda r: json_response({"status": "ok"})
        self.routes[("GET", "/echo")] = self.echo
        self.routes[("GET", "/headers")] = lambda r: json_response(r.headers)
        self.routes[("GET", "/slow")] = self.slow
        self.routes[("POST", "/json")] = self.post_json

    def index(self, _: Request) -> Response:
        html = (
            "<h1>netlab server</h1><ul>"
            "<li>GET /health</li><li>GET /echo?msg=hello</li><li>GET /headers</li>"
            "<li>GET /slow?ms=300</li><li>POST /json</li><li>GET /static/&lt;file&gt;</li></ul>"
        )
        return Response(200, {"Content-Type": "text/html; charset=utf-8"}, html.encode())

    def echo(self, req: Request) -> Response:
        return text(req.query.get("msg", [""])[0])

    def slow(self, req: Request) -> Response:
        try:
            ms = min(int(req.query.get("ms", ["200"])[0]), 2000)
        except ValueError:
            raise HttpError(400, "ms must be an integer") from None
        time.sleep(max(ms, 0) / 1000)
        return json_response({"slept_ms": ms})

    def post_json(self, req: Request) -> Response:
        try:
            data = json.loads(req.body or b"null")
        except json.JSONDecodeError as exc:
            raise HttpError(400, f"invalid JSON: {exc.msg}") from None
        keys = sorted(data) if isinstance(data, dict) else []
        return json_response({"received": data, "bytes": len(req.body), "keys": keys})

    def static(self, req: Request) -> Response:
        rel = unquote(req.path[len("/static/"):])
        candidate = (self.public_dir / rel).resolve()
        # Reject path traversal such as /static/../../etc/passwd
        if not candidate.is_relative_to(self.public_dir) or not candidate.is_file():
            raise HttpError(404)
        ctype = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        return Response(200, {"Content-Type": ctype}, candidate.read_bytes())

    # ----- dispatch -----
    def dispatch(self, req: Request) -> Response:
        method = "GET" if req.method == "HEAD" else req.method
        if req.path.startswith("/static/") and method == "GET":
            return self.static(req)
        handler = self.routes.get((method, req.path))
        if handler:
            return handler(req)
        allowed = sorted({m for (m, p) in self.routes if p == req.path})
        if allowed:
            resp = text("method not allowed", 405)
            resp.headers["Allow"] = ", ".join(allowed)
            return resp
        raise HttpError(404)

    # ----- connection handling -----
    def handle(self, conn: socket.socket, addr: tuple) -> None:
        start = time.perf_counter()
        method, target, status = "-", "-", 500
        with conn:
            conn.settimeout(READ_TIMEOUT_S)
            try:
                req = read_request(conn)
                if req is None:
                    return
                method, target = req.method, req.target
                try:
                    resp = self.dispatch(req)
                except HttpError as err:
                    resp = text(f"{err.status} {err}\n", err.status)
                conn.sendall(serialize(resp, head_only=req.method == "HEAD"))
                status = resp.status
            except socket.timeout:
                conn.sendall(serialize(text("request timeout\n", 408)))
                status = 408
            except HttpError as err:
                conn.sendall(serialize(text(f"{err.status} {err}\n", err.status)))
                status = err.status
            except Exception as exc:  # last resort: never crash the thread silently
                print(f"error handling {addr}: {exc!r}")
                try:
                    conn.sendall(serialize(text("internal error\n", 500)))
                except OSError:
                    pass
            finally:
                ms = (time.perf_counter() - start) * 1000
                print(f"{addr[0]}:{addr[1]} {method} {target} -> {status} ({ms:.1f} ms)", flush=True)

    def serve_forever(self) -> None:
        self.sock.settimeout(0.3)
        try:
            while not self._stop.is_set():
                try:
                    conn, addr = self.sock.accept()
                except socket.timeout:
                    continue
                threading.Thread(target=self.handle, args=(conn, addr), daemon=True).start()
        finally:
            self.sock.close()

    def shutdown(self) -> None:
        self._stop.set()


def main() -> None:
    parser = argparse.ArgumentParser(description="Raw-socket HTTP server")
    parser.add_argument("--host", default="127.0.0.1", help="use 0.0.0.0 to accept remote connections")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--public", default="public", help="directory served under /static/")
    args = parser.parse_args()
    server = HttpServer(args.host, args.port, args.public)
    print(f"listening on http://{server.host}:{server.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down")
        server.shutdown()


if __name__ == "__main__":
    main()

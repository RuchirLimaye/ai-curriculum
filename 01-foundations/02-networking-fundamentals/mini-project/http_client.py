"""Minimal HTTP client over raw sockets: shows exactly what travels on the wire.

python http_client.py GET http://127.0.0.1:8080/health
python http_client.py POST http://127.0.0.1:8080/json --data '{"a": 1}'
python http_client.py GET https://example.com/        (TLS via ssl module)
"""
from __future__ import annotations

import argparse
import socket
import ssl
from urllib.parse import urlsplit


def request(method: str, url: str, data: str | None = None, show_request: bool = True) -> tuple[int, dict[str, str], bytes]:
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError("URL must start with http:// or https://")
    port = u.port or (443 if u.scheme == "https" else 80)
    target = (u.path or "/") + (f"?{u.query}" if u.query else "")
    body = data.encode() if data is not None else b""

    lines = [f"{method} {target} HTTP/1.1", f"Host: {u.netloc}", "User-Agent: netlab-client/1.0", "Connection: close"]
    if data is not None:
        lines += ["Content-Type: application/json", f"Content-Length: {len(body)}"]
    raw = ("\r\n".join(lines) + "\r\n\r\n").encode() + body
    if show_request:
        print(">>> REQUEST\n" + raw.decode(errors="replace"))

    with socket.create_connection((u.hostname, port), timeout=5) as sock:
        if u.scheme == "https":
            ctx = ssl.create_default_context()  # verifies certificate chain and hostname
            sock = ctx.wrap_socket(sock, server_hostname=u.hostname)
        sock.sendall(raw)
        chunks = []
        while chunk := sock.recv(4096):
            chunks.append(chunk)
    response = b"".join(chunks)
    head, _, payload = response.partition(b"\r\n\r\n")
    head_lines = head.decode("iso-8859-1").split("\r\n")
    status = int(head_lines[0].split(" ", 2)[1])
    headers = {k.lower(): v.strip() for k, _, v in (l.partition(":") for l in head_lines[1:])}
    return status, headers, payload


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("method", choices=["GET", "POST", "HEAD"])
    p.add_argument("url")
    p.add_argument("--data")
    a = p.parse_args()
    status, headers, payload = request(a.method, a.url, a.data)
    print(f"<<< RESPONSE status={status}")
    for k, v in headers.items():
        print(f"{k}: {v}")
    print()
    print(payload.decode(errors="replace"))


if __name__ == "__main__":
    main()

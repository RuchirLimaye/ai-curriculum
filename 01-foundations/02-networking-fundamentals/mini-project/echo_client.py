"""Echo client for echo_server.py (TCP or UDP)."""
from __future__ import annotations

import argparse
import socket


def tcp_echo(host: str, port: int, message: str) -> str:
    with socket.create_connection((host, port), timeout=3) as s:
        s.sendall(message.encode())
        s.shutdown(socket.SHUT_WR)  # tell the server we are done sending
        chunks = []
        while chunk := s.recv(1024):
            chunks.append(chunk)
    return b"".join(chunks).decode()


def udp_echo(host: str, port: int, message: str) -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(2)
        s.sendto(message.encode(), (host, port))
        data, _ = s.recvfrom(2048)
    return data.decode()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("message")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=9000)
    p.add_argument("--udp", action="store_true")
    a = p.parse_args()
    fn = udp_echo if a.udp else tcp_echo
    print(fn(a.host, a.port, a.message))


if __name__ == "__main__":
    main()

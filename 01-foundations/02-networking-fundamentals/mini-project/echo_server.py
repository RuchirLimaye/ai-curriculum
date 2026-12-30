"""TCP and UDP echo servers using raw sockets.

TCP: python echo_server.py --port 9000
UDP: python echo_server.py --port 9000 --udp
Test: python echo_client.py --port 9000 "hello"   (or: nc 127.0.0.1 9000)
"""
from __future__ import annotations

import argparse
import socket
import threading


def handle_tcp(conn: socket.socket, addr: tuple) -> None:
    with conn:
        print(f"[tcp] connected {addr[0]}:{addr[1]}")
        while True:
            data = conn.recv(1024)  # b"" means the peer closed the connection
            if not data:
                break
            conn.sendall(data)
        print(f"[tcp] closed {addr[0]}:{addr[1]}")


def serve_tcp(host: str, port: int) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen()
        print(f"[tcp] listening on {host}:{port}")
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=handle_tcp, args=(conn, addr), daemon=True).start()


def serve_udp(host: str, port: int) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as srv:
        srv.bind((host, port))
        print(f"[udp] listening on {host}:{port}")
        while True:
            data, addr = srv.recvfrom(2048)  # each datagram is separate; no connection
            print(f"[udp] {len(data)} bytes from {addr}")
            srv.sendto(data, addr)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=9000)
    p.add_argument("--udp", action="store_true")
    a = p.parse_args()
    try:
        (serve_udp if a.udp else serve_tcp)(a.host, a.port)
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()

# MP5 - Networking from Scratch: Echo and HTTP Server on Raw Sockets

**Module:** 05 Networking | **Needs:** Python 3.9+ (standard library only), `curl`, `nc` (optional)

## Goal
Learn how TCP, UDP and HTTP really work by implementing them with plain sockets: a TCP/UDP echo server and client, a small multi-threaded HTTP/1.1 server (routing, JSON, static files, error handling, path-traversal protection), a raw HTTP/HTTPS client that prints exactly what goes on the wire, and a test suite.

## Files
| File | Purpose |
|---|---|
| `echo_server.py` / `echo_client.py` | TCP and UDP echo (shows streams vs datagrams) |
| `http_server.py` | HTTP/1.1 server built on sockets |
| `http_client.py` | raw HTTP/HTTPS client (shows request and response bytes) |
| `test_netlab.py` | 11 unit tests (`python -m unittest -v`) |
| `public/index.html` | a static file served under `/static/` |

## Run
```bash
cd mini-project
# 1. Echo
python3 echo_server.py --port 9000 &            # TCP server
python3 echo_client.py --port 9000 "hello"
nc 127.0.0.1 9000                                # type text, see it echoed (Ctrl+C to quit)
python3 echo_server.py --port 9001 --udp &       # UDP server
python3 echo_client.py --udp --port 9001 "ping"

# 2. HTTP server
python3 http_server.py --port 8080 &
curl -v http://127.0.0.1:8080/health
curl 'http://127.0.0.1:8080/echo?msg=hello%20world'
curl -X POST -d '{"a": 1}' http://127.0.0.1:8080/json
curl http://127.0.0.1:8080/static/index.html
curl -i -X POST http://127.0.0.1:8080/health     # 405 + Allow header
curl -i http://127.0.0.1:8080/nope               # 404
printf 'BAD\r\n\r\n' | nc 127.0.0.1 8080          # 400 (malformed request)
python3 http_client.py GET http://127.0.0.1:8080/headers
python3 http_client.py GET https://example.com/  # TLS: handshake + verification via ssl module

# 3. Tests
python3 -m unittest -v
```

## How it works

### 1. TCP echo: the socket lifecycle
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    S->>S: socket() bind() listen()
    C->>S: connect() (3-way handshake)
    S->>S: accept() returns new connection socket
    C->>S: send(b"hello")
    S->>C: recv() then sendall() echo
    C->>S: shutdown(SHUT_WR) (done sending)
    S->>S: recv() returns b"" (peer closed)
    S->>C: close()
```
- The **listening socket** accepts; each client gets its **own connection socket**, handled in a thread, so slow clients do not block others.
- `recv()` returning `b""` means the peer closed: the only reliable end-of-stream signal.
- UDP: `SOCK_DGRAM`, no `accept`; `recvfrom` gives data plus sender address; messages are independent and may be lost (not on loopback, but on real networks).

### 2. HTTP server: parsing and responding
```mermaid
flowchart TD
    A[accept connection] --> B[recv until blank line CRLF CRLF]
    B --> C{headers > 16 KB?}
    C -->|yes| E400[400]
    C -->|no| D[parse request line + headers]
    D --> F{valid?}
    F -->|no| E400
    F -->|yes| G[read body by Content-Length, limit 1 MB]
    G --> H{too large?}
    H -->|yes| E413[413]
    H -->|no| I[dispatch]
    I --> J{route exists?}
    J -->|exact path, other method| E405[405 + Allow]
    J -->|no| E404[404]
    J -->|yes| K[handler returns Response]
    K --> L[serialize: status line + headers + body]
    L --> M[sendall, close, log line with latency]
```
What this teaches:
- An HTTP request is just text: request line, headers, blank line, body. `read_request` loops on `recv` until it sees `\r\n\r\n` (TCP gives bytes, not messages: **framing**).
- `Content-Length` tells how many body bytes follow; the server must keep reading until it has all of them.
- Safety limits: max header size, max body size, read timeout (5 s) prevent resource exhaustion by slow or huge clients (basic DoS hygiene).
- **Routing**: a dict `(method, path) -> handler`. The 405 vs 404 distinction is computed from the set of methods registered for the path; `Allow` header is required by the RFC.
- **HEAD** is handled like GET but without a body, while keeping `Content-Length`.
- **Path traversal protection**: `/static/../secret.txt` and `%2e%2e` variants are resolved with `Path.resolve()` and rejected unless the result is inside `public/` (`is_relative_to`). This is a classic vulnerability; the test `test_path_traversal_blocked` proves the defence.
- **Concurrency**: one thread per connection; `/slow?ms=300` plus the test `test_concurrent_requests_overlap` shows four 300 ms requests finishing in about 0.3 s, not 1.2 s.
- `Connection: close` keeps the design simple. Real servers support keep-alive, chunked encoding, HTTP/2, TLS: this is why we use frameworks like FastAPI/uvicorn in production.
- The port-0 trick in tests: asking the OS for a free port avoids collisions.
- Logging: `client:port METHOD target -> status (ms)`, the same info you will later get from uvicorn/Nginx access logs.

### 3. The client
`http_client.py` assembles a request by hand (`Host` header is mandatory in HTTP/1.1), connects with `socket.create_connection`, optionally wraps the socket with `ssl.create_default_context().wrap_socket(..., server_hostname=host)` (certificate chain **and** hostname verification), sends, then reads until the server closes. Compare its printout with `curl -v`.

## Tasks
Core:
1. Run everything above and record the output of each command in a notes file.
2. Use `tcpdump -i lo -nn port 8080 -A` (needs sudo) while you curl the server: find the handshake and the request text.
3. Break it on purpose: send a header larger than 16 KB, a negative `Content-Length`, a body shorter than declared (use `nc`); explain each result.
4. Add a `GET /time` route returning the server time as JSON, plus a test.

Extensions (pick 2):
- **Keep-alive**: support `Connection: keep-alive` and serve several requests per connection (loop in `handle`, idle timeout).
- **Thread pool**: replace thread-per-connection with a bounded `ThreadPoolExecutor`; observe behaviour under load with `ab`, `wrk`, or a Python load script.
- **asyncio version**: reimplement the server using `asyncio.start_server`; compare code and throughput.
- **Chunked/SSE**: add `/stream` that sends `text/event-stream` events every 200 ms; view with `curl -N`.
- **Rate limiter**: per-IP token bucket; return 429 with `Retry-After`.
- **TLS**: wrap the server socket with a self-signed certificate (`openssl req -x509 ...`) and call it with `curl -k` then with `--cacert`.
- **Reverse proxy**: write `proxy.py` that forwards requests to the server and adds `X-Forwarded-For`; put timing logs in both.

## Acceptance checklist
- [ ] All 11 tests pass; you added at least 2 tests of your own
- [ ] You can explain TCP framing and why `recv` can return partial data
- [ ] You can explain why path traversal is dangerous and how it is prevented here
- [ ] You can map each part of a `curl -v` output to bytes seen by the server
- [ ] You can explain how this toy differs from uvicorn/Nginx (keep-alive, HTTP/2, TLS, async, security hardening)

## Troubleshooting
| Problem | Fix |
|---|---|
| `Address already in use` | another process uses the port: `ss -tulpn | grep :8080`; choose another port |
| Cannot reach from another machine | start with `--host 0.0.0.0` and allow the port in the firewall |
| `nc` flags differ | try `nc -l -p 9000` or `ncat`; Debian's `netcat-openbsd` uses `nc -l 9000` |
| `is_relative_to` missing | needs Python 3.9+ |
| `http_client.py` TLS error | corporate proxy or missing CA certificates (see worksheet C3) |

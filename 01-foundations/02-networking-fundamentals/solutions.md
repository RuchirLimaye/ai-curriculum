# 05 - Networking: Solutions

## Part A
1. Application (HTTP, DNS, SSH), Transport (TCP, UDP, QUIC), Internet (IP, ICMP), Link (Ethernet, Wi-Fi/ARP).
2. /26 means 6 host bits: 64 addresses, 62 usable. Network `10.20.30.0`, broadcast `10.20.30.63`.
3. `172.20.5.9` is private (172.16.0.0/12 covers 172.16-172.31). `172.32.5.9` is public.
4. 127.0.0.1: only reachable from the same machine. 0.0.0.0: listens on all interfaces, reachable from other hosts (and needed in containers).
5. TCP: web/APIs, SSH, databases. UDP: DNS, live video/voice, gaming, QUIC/HTTP3.
6. Client SYN, server SYN-ACK, client ACK; the connection is established and sequence numbers synchronised.
7. Caching: resolvers (and OS/browser) keep the old answer until the TTL expires. Lower TTL before planned changes.
8. A maps a name to an IP; CNAME maps a name to another name (alias) that is then resolved.
9. Each request carries all needed info; the server stores no per-client memory between requests. State is kept via cookies/tokens, server-side sessions in a DB/Redis, or client-side tokens.
10. GET, HEAD, PUT, DELETE, OPTIONS. Idempotent requests can be retried safely after timeouts; for POST use idempotency keys.
11. 401: not authenticated (missing/invalid credentials); 403: authenticated but not permitted. 502: proxy got an invalid/no response from upstream; 504: upstream did not respond in time.
12. Encryption, integrity, server authentication. The certificate proves the holder controls the domain's private key, vouched for by a trusted CA.
13. Server Name Indication: the client states the hostname in the TLS handshake so one IP can serve many certificates.
14. L4 balances TCP connections without understanding HTTP; L7 inspects HTTP (paths, headers) for smarter routing, TLS termination and retries.
15. TLS termination, routing multiple services, rate limiting/auth, compression/caching, load balancing, timeouts, hiding internals.
16. Proxy buffering. Disable it (`proxy_buffering off`, header `X-Accel-Buffering: no`) and use long read timeouts.
17. `localhost` in a container refers to the container's own network namespace. Use the service name or `host.docker.internal`.
18. Server-Side Request Forgery: attacker makes your server fetch internal URLs (cloud metadata, DB). Mitigate: allow-list domains, block private/link-local IPs after DNS resolution, no redirects to internal hosts, network egress rules, IMDSv2.
19. TCP is a byte stream; `recv(n)` returns up to n bytes, possibly less or multiple messages together. Framing = delimiters or length prefixes to mark message boundaries (HTTP uses blank line + Content-Length/chunked).
20. Users experience the slow tail; many requests make a page slow if any is slow; averages hide outliers.

## Part B (key commands)
```bash
ip -br addr; ip route | head                                  # 1: default route line "default via ... dev X"
ping -c3 example.com; traceroute example.com                  # 2
dig example.com A; dig example.com AAAA +short; dig example.com NS +short; dig example.com MX +short   # 3 (TTL in 2nd column)
curl -v https://example.com 2>&1 | head -40                   # 4
for u in https://example.com https://httpbin.org/status/404 https://github.com; do curl -o /dev/null -s -w "$u %{http_code} %{time_total}s\n" "$u"; done   # 5
python3 -m http.server 8123 & ss -tulpn | grep 8123; curl -I localhost:8123; kill %1   # 6
python3 -m http.server 8123 --bind 127.0.0.1                  # 7 only local; --bind 0.0.0.0 reachable via LAN IP
nc -l 9000    # terminal 1 ;   nc 127.0.0.1 9000   # terminal 2     # 8 (some nc need: nc -l -p 9000)
nc -zv 127.0.0.1 22; nc -zv 127.0.0.1 5432                    # 9
echo "127.0.0.1 myapp.local" | sudo tee -a /etc/hosts         # 10
curl --resolve example.com:443:93.184.216.34 https://example.com/ -I   # 11 (use a current IP from dig)
printf 'BAD\r\n\r\n' | nc 127.0.0.1 8080                       # 12 -> 400
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null | openssl x509 -noout -subject -dates   # 13
```
14:
```python
import socket
with socket.create_connection(("example.com", 80), timeout=5) as s:
    s.sendall(b"GET / HTTP/1.1\r\nHost: example.com\r\nConnection: close\r\n\r\n")
    data = b""
    while chunk := s.recv(4096):
        data += chunk
print(data.split(b"\r\n", 1)[0].decode())
```
15:
```python
import random, time, httpx

def fetch_json(url: str, retries: int = 5, timeout: float = 10.0) -> dict:
    with httpx.Client(timeout=timeout) as client:
        for attempt in range(retries):
            try:
                r = client.get(url)
            except (httpx.TimeoutException, httpx.TransportError):
                r = None
            if r is not None and r.status_code not in (429, 500, 502, 503, 504):
                r.raise_for_status()
                return r.json()
            delay = min(2 ** attempt, 30) + random.random()
            if r is not None and "retry-after" in r.headers:
                try: delay = max(delay, float(r.headers["retry-after"]))
                except ValueError: pass
            time.sleep(delay)
    raise RuntimeError(f"giving up on {url}")
```
16: /18 each: `10.0.0.0/18`, `10.0.64.0/18`, `10.0.128.0/18`, `10.0.192.0/18`, each with 16,382 usable hosts.
17: Look for `[S]`, `[S.]`, `[.]` flags then `GET / HTTP/1.1` in the payload (`-A` shows ASCII).

## Part C
1. Service not running; wrong port; bound to a different interface/IP (e.g., only 127.0.0.1 inside container, or IPv6 vs IPv4); firewall rejecting; crashed during startup.
2. Firewall/security group dropping packets; wrong IP or route; host down/unreachable network; overloaded server.
3. Corporate TLS inspection proxy or missing CA bundle on the server: install the CA (`update-ca-certificates`), set `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE`; do not disable verification.
4. The app is bound to `127.0.0.1` inside the container; bind `0.0.0.0` so the published port can reach it.
5. A proxy/load-balancer timeout (e.g., Nginx `proxy_read_timeout`, ALB idle timeout 60 s): increase it, stream results, or make the job asynchronous (202 + polling).
6. Use a user-defined network (`docker network create`; Compose does this automatically) because the default bridge lacks name-based DNS.
7. The peer closed the connection but your app has not closed its socket: leak (missing `close()`/context manager).
8. `proxy_buffering off;` and `X-Accel-Buffering: no`, increase `proxy_read_timeout`, ensure the app flushes chunks, disable gzip for the stream.
9. Check `/etc/resolv.conf` or `resolvectl status`, VPN/split DNS, search domains, firewall blocking local resolver, IPv6 vs IPv4 preference.

## Part D (answer sketch)
```mermaid
flowchart LR
    B[Browser] -->|1 DNS| R[(Resolver)]
    B -->|2 HTTPS 443| CDN[CDN / WAF - TLS ends here or passes]
    CDN -->|443| LB[Load balancer public subnet, TLS cert]
    LB -->|80/8000 plain or re-encrypted| ING[Ingress controller]
    ING -->|8000| API[API pods]
    API -->|6333 private| VDB[(Vector DB private subnet)]
    API -->|443 egress| NAT[NAT gateway] --> LLM[External LLM API]
```
Open ports: Internet to LB 443 only; LB to nodes app ports; DB subnet only from API security group; egress via NAT only.

## Part E
1. 443; 5432; 22.
2. `Authorization`.
3. 429.
4. Listening TCP/UDP sockets with owning processes (and numeric ports).
5. AAAA.

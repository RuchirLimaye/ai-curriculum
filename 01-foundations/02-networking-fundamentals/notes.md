# 05 - Networking Basics: Notes

Goal: understand how machines talk to each other well enough to build, deploy and debug APIs, containers, and clusters.

## Contents
1. Layers and the big picture
2. IP addressing, subnets, CIDR, routing
3. Ports, sockets, TCP vs UDP
4. DNS
5. HTTP in depth
6. HTTPS and TLS
7. Proxies, load balancers, gateways
8. Network security basics
9. Docker, Kubernetes and cloud networking primer
10. Real-time and streaming protocols
11. Tools and a debugging method
12. Socket programming essentials (Python)
13. Performance concepts

---

## 1. Layers and the big picture

```mermaid
flowchart TB
    A[Application: HTTP, gRPC, DNS, SSH, SMTP] --> T[Transport: TCP, UDP, QUIC<br/>ports, reliability]
    T --> N[Network: IP<br/>addresses, routing]
    N --> L[Link: Ethernet, Wi-Fi<br/>MAC addresses, frames]
    L --> P[Physical: cables, radio]
```
- Each layer **encapsulates** the one above: HTTP message inside TCP segment inside IP packet inside Ethernet frame.
- OSI has 7 layers (useful vocabulary: "L4 load balancer" works at transport, "L7" at application); the practical TCP/IP model has 4.
- **Latency** (delay), **bandwidth** (capacity), **throughput** (achieved rate), **jitter**, **packet loss** are the key quality measures.

```mermaid
sequenceDiagram
    participant C as Client
    participant D as DNS resolver
    participant S as Server
    C->>D: A record for api.example.com?
    D-->>C: 203.0.113.10
    C->>S: TCP SYN
    S-->>C: SYN-ACK
    C->>S: ACK  (connection open)
    C->>S: TLS ClientHello
    S-->>C: certificate + key exchange
    Note over C,S: encrypted channel ready
    C->>S: HTTP GET /v1/models
    S-->>C: 200 OK + JSON
```

## 2. IP addressing, subnets, CIDR, routing

- **IPv4**: 32 bits written as four decimal bytes `192.168.1.25`. **IPv6**: 128 bits in hex `2001:db8::1`.
- **Private ranges** (not routable on the Internet): `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. Special: `127.0.0.0/8` loopback (`localhost`), `169.254.0.0/16` link-local, `0.0.0.0` "any/unspecified".
- **CIDR** `10.0.1.0/24`: first 24 bits are the network, last 8 identify hosts: $2^{8}-2 = 254$ usable hosts (minus network and broadcast). General: hosts $= 2^{32-p} - 2$.
- **Subnet mask** `/24` = `255.255.255.0`. Two hosts talk directly if on the same subnet; otherwise via the **default gateway** (router).
- **Routing**: each router forwards packets by longest-prefix match in a routing table. `ip route`, `traceroute`.
- **NAT**: many private hosts share one public IP (your home router; cloud NAT gateway). Inbound connections need port forwarding / load balancer.
- **DHCP** hands out IPs; static IPs for servers; **ARP** maps IP to MAC on a LAN.
- Cloud: **VPC** = your private network; **subnets** (public with route to Internet Gateway; private via NAT); **security groups** (stateful per-instance firewalls); **NACLs** (stateless subnet-level); **peering/VPN/Direct Connect** link networks.

Quick CIDR practice:
| CIDR | Addresses | Usable |
|---|---|---|
| /32 | 1 | single host |
| /30 | 4 | 2 |
| /24 | 256 | 254 |
| /16 | 65,536 | 65,534 |
| /8 | 16,777,216 | |

## 3. Ports, sockets, TCP vs UDP

- A **port** (0-65535) identifies an application endpoint on a host. A connection is defined by the 5-tuple: protocol, src IP, src port, dst IP, dst port.
- **Well-known** (0-1023, need root to bind): 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS. **Registered/common**: 3306 MySQL, 5432 Postgres, 6379 Redis, 6333 Qdrant, 9200 Elasticsearch, 27017 MongoDB, 8000/8080 dev servers, 11434 Ollama. **Ephemeral** (~32768+) for client side.
- **Socket**: OS API endpoint (`socket`, `bind`, `listen`, `accept`, `connect`, `send`, `recv`, `close`).
- **Bind address**: `127.0.0.1` = local only; `0.0.0.0` = all interfaces (needed inside containers so published ports work; mind security).

| | TCP | UDP |
|---|---|---|
| Connection | yes (3-way handshake) | no |
| Reliability | ordered, retransmission, flow/congestion control | none (app handles) |
| Use | HTTP(S), SSH, databases | DNS, video/voice, QUIC/HTTP3, games, metrics |
| Overhead / latency | more | less |

TCP states you meet: `LISTEN`, `ESTABLISHED`, `TIME_WAIT`, `CLOSE_WAIT` (many = app is not closing sockets). Keep-alive connections and connection pools avoid repeated handshakes.

## 4. DNS

Maps names to records.
| Record | Meaning |
|---|---|
| A / AAAA | name to IPv4 / IPv6 |
| CNAME | alias to another name |
| MX | mail servers |
| TXT | arbitrary text (SPF, verification) |
| NS | authoritative name servers |
| SRV | service location (host+port) |

Resolution: app asks the OS resolver (`/etc/resolv.conf`, `systemd-resolved`), which asks a recursive resolver (ISP, 1.1.1.1, 8.8.8.8); it walks root, TLD (`.com`), then the domain's authoritative servers; results are **cached** for the record's **TTL**.
- `/etc/hosts` overrides DNS locally.
- Debug: `dig example.com`, `dig +short A example.com`, `dig @8.8.8.8 example.com`, `nslookup`, `resolvectl status`.
- In Docker Compose and Kubernetes, **service names** are DNS names (`http://qdrant:6333`, `svc.namespace.svc.cluster.local`).
- Typical failures: wrong record, stale cache (TTL), split-horizon DNS, missing search domain, IPv6-only resolution.

## 5. HTTP in depth

**Request**
```
POST /v1/chat HTTP/1.1
Host: api.example.com
Authorization: Bearer sk-...
Content-Type: application/json
Content-Length: 27

{"prompt": "hello", "n": 1}
```
**Response**
```
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 41
Cache-Control: no-store

{"id": "abc", "text": "Hi there!"}
```
- **Methods**: `GET` (read, safe, idempotent), `POST` (create/action, not idempotent), `PUT` (replace, idempotent), `PATCH` (partial update), `DELETE` (idempotent), `HEAD` (headers only), `OPTIONS` (CORS preflight, allowed methods).
- **URL anatomy**: `https://user@host:443/path/to/res?x=1&y=2#frag` = scheme, authority, path, query, fragment. Percent-encode special chars (`%20`).
- **Status codes**: 1xx info, 2xx success, 3xx redirect (301, 302, 304 not modified), 4xx client error (400, 401 unauthenticated, 403 forbidden, 404, 405, 409, 413, 415, 422, 429), 5xx server error (500, 502 bad gateway, 503 unavailable, 504 gateway timeout).
- **Headers**: `Content-Type`, `Accept`, `Authorization`, `User-Agent`, `Cache-Control`, `ETag`/`If-None-Match`, `Cookie`/`Set-Cookie`, `Origin`/CORS (`Access-Control-Allow-Origin`), `Retry-After`, `X-Request-ID`, `X-Forwarded-For`, `Transfer-Encoding: chunked`, `Content-Encoding: gzip`.
- **Body formats**: JSON (default for APIs), form data, multipart/form-data (file upload), protobuf, NDJSON (line-delimited JSON streams).
- **Versions**: HTTP/1.1 (text, one request at a time per connection, keep-alive), HTTP/2 (binary, multiplexed streams, header compression), HTTP/3 (over QUIC/UDP).
- **Statelessness**: each request stands alone; state via tokens, cookies, DB.
- **Idempotency & retries**: only retry idempotent requests automatically, or use idempotency keys for POST.
- **Auth**: API keys, Bearer/JWT tokens, OAuth2, mTLS. Always over HTTPS.
- **CORS**: browser rule blocking cross-origin JS calls unless the server returns allowing headers; not a server-to-server concern.
- **Cookies**: `HttpOnly`, `Secure`, `SameSite`.
- **Caching**: `Cache-Control: max-age`, `ETag`, CDN edge caching.
- **Streaming**: Server-Sent Events (`Content-Type: text/event-stream`) used for LLM token streaming; chunked transfer; WebSockets (upgrade handshake) for bidirectional.
- **Timeouts**: connect, read, total, and idle. Every client call should set them.

## 6. HTTPS and TLS

TLS gives **confidentiality** (encryption), **integrity** (tamper detection), **authentication** (server identity via certificate).
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello (versions, ciphers, SNI hostname)
    S-->>C: ServerHello + certificate chain
    C->>C: verify chain to trusted CA, hostname, expiry
    C->>S: key exchange (ephemeral Diffie-Hellman)
    Note over C,S: both derive session keys
    C->>S: encrypted application data
```
- **Certificates** (X.509) bind a public key to a domain, signed by a **CA**; clients trust root CAs in their store. Let's Encrypt issues free ones (ACME, auto-renew; cert-manager in Kubernetes).
- **SNI** lets one IP host many domains. **mTLS**: client also presents a certificate (service meshes).
- Self-signed certs: ok for local dev; do not disable verification in production code (`verify=False` is a vulnerability).
- Inspect: `openssl s_client -connect host:443 -servername host`, `curl -v https://host`.
- Common errors: expired cert, hostname mismatch, incomplete chain, clock skew, unknown CA (corporate proxy).

## 7. Proxies, load balancers, gateways

- **Forward proxy**: client-side, egress control (corporate). **Reverse proxy**: server-side, sits in front of apps (Nginx, Caddy, Traefik, Envoy, HAProxy): TLS termination, routing by host/path, compression, caching, rate limiting, auth.
- **Load balancer**: spreads traffic over healthy backends. **L4** (TCP-level; fast) vs **L7** (HTTP-aware; routing by path/header). Algorithms: round-robin, least connections, hash (sticky sessions). **Health checks** remove unhealthy backends.
- **API gateway**: auth, rate limits, quotas, routing, observability (Kong, Apigee, AWS API Gateway). **Ingress** (Kubernetes) = L7 entry rules into a cluster.
- Preserve client info: `X-Forwarded-For`, `X-Forwarded-Proto`, `Forwarded`; the app must trust only known proxies.
- **Timeouts** at each hop must be consistent; streaming/SSE needs long read timeouts and disabled proxy buffering (`proxy_buffering off`).
- **CDN**: caches static content close to users.

Nginx reverse proxy snippet:
```nginx
server {
  listen 80;
  server_name api.example.com;
  location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_read_timeout 300s;
    proxy_buffering off;      # for SSE / token streaming
  }
}
```

## 8. Network security basics

- **Firewalls / security groups**: allow only needed inbound ports; default deny. Restrict SSH to your IP/VPN; keep databases on private subnets; never expose Redis/Postgres/Qdrant/Ollama to the Internet without auth.
- **Least exposure**: bind to `127.0.0.1` unless remote access is needed; use SSH tunnels/VPN (WireGuard, Tailscale).
- **Common attacks**: port scanning, brute force (SSH), DDoS, MITM (stopped by TLS verification), SSRF (server fetches attacker-chosen URLs: validate and allow-list), DNS spoofing, open resolvers.
- **Rate limiting**, request size limits, timeouts, input validation, CORS allow-lists.
- **Secrets in transit**: only over TLS; never in URLs (logged); use headers.
- Only scan or probe systems you own or have permission to test.

## 9. Docker, Kubernetes and cloud networking primer

- **Docker**: default `bridge` network; containers get private IPs; `-p host:container` publishes a port via NAT; user-defined networks give DNS by container/service name; `host` network shares the host stack. Inside a container `localhost` is the container itself, not the host (use `host.docker.internal` or a service name).
- **Compose**: services reach each other by service name on the project network.
- **Kubernetes**: every Pod has its own IP; **Service** (ClusterIP/NodePort/LoadBalancer) gives a stable virtual IP + DNS name; **Ingress/Gateway** for HTTP routing; **NetworkPolicy** restricts pod traffic; CNI plugins (Calico, Cilium) implement networking.
- **Cloud**: VPC, subnets, route tables, internet/NAT gateways, load balancers (ALB/NLB), security groups, private endpoints, DNS (Route 53/Cloud DNS).

```mermaid
flowchart LR
    U[User] --> DNS[(DNS)]
    U --> CDN[CDN / WAF]
    CDN --> LB[Cloud load balancer]
    LB --> ING[Ingress controller]
    ING --> SVC[Service ClusterIP]
    SVC --> P1[Pod A]
    SVC --> P2[Pod B]
    P1 --> DB[(Private DB subnet)]
```

## 10. Real-time and streaming protocols

| Protocol | Direction | Use |
|---|---|---|
| Polling | client pulls | simple, wasteful |
| Long polling | client pulls, server holds | legacy |
| **SSE** | server to client over HTTP | LLM token streams, notifications |
| **WebSocket** | both ways, persistent | chat, collaborative apps, voice agents |
| **gRPC** (HTTP/2 + protobuf) | unary and streaming | service-to-service, model servers |
| **WebRTC** | peer-to-peer media | real-time audio/video |
| Message queues (Kafka, RabbitMQ, NATS) | async pub/sub | decoupled pipelines |

## 11. Tools and a debugging method

```bash
ip addr ; ip route ; ping -c3 host ; traceroute host ; mtr host
dig +short example.com ; nslookup example.com ; resolvectl status
ss -tulpn ; ss -tan state established ; lsof -i :8000
curl -v URL ; curl -I URL ; curl -o /dev/null -s -w '%{http_code} %{time_total}\n' URL
curl -X POST -H 'Content-Type: application/json' -d '{"a":1}' URL
curl --resolve api.local:443:127.0.0.1 https://api.local/ -k      # test a name without DNS
nc -zv host 5432 ; nc -l 9000                                      # port test / listen
openssl s_client -connect host:443 -servername host
tcpdump -i any port 8000 -nn ; wireshark                           # packet capture (advanced)
nmap -p 22,80,443 host                                             # only on hosts you own
iperf3 -s / iperf3 -c host                                         # bandwidth
```
**Method (bottom up)**:
```mermaid
flowchart TD
    A[1 Is the link/IP up?<br/>ip addr, ping gateway] --> B[2 Can I resolve the name?<br/>dig]
    B --> C[3 Can I reach the IP/port?<br/>nc -zv, traceroute]
    C --> D[4 Is the service listening and bound correctly?<br/>ss -tulpn]
    D --> E[5 Firewall / security group / NetworkPolicy?]
    E --> F[6 TLS ok?<br/>openssl s_client]
    F --> G[7 App-level: status, logs, headers<br/>curl -v]
```
| Symptom | Meaning |
|---|---|
| `Connection refused` | host reachable, nothing listening on that port (or bound to localhost only) |
| `Connection timed out` | packets dropped: firewall, wrong IP/route, host down |
| `No route to host` | routing/ARP problem |
| `Name or service not known` | DNS failure |
| `SSL certificate problem` | TLS validation failure |
| `502 Bad Gateway` | proxy could not get a valid response from upstream |
| `504 Gateway Timeout` | upstream too slow; raise timeout or fix slowness |
| `Connection reset by peer` | server/proxy closed abruptly (crash, limit, idle timeout) |

## 12. Socket programming essentials (Python)

```python
import socket

# server
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 9000))
    srv.listen()
    conn, addr = srv.accept()
    with conn:
        data = conn.recv(1024)
        conn.sendall(data)

# client
with socket.create_connection(("127.0.0.1", 9000), timeout=3) as s:
    s.sendall(b"hello")
    print(s.recv(1024))
```
Key lessons: TCP is a **byte stream** with no message boundaries (you must frame messages: length prefix, delimiter, or HTTP's Content-Length); `recv` may return fewer bytes than asked; `sendall` loops until everything is sent; always set timeouts; one thread/async task per connection or use `selectors`/`asyncio`; handle partial reads and disconnects (empty `recv`). MP5 implements all of this.

## 13. Performance concepts

- **RTT** (round-trip time) dominates small requests; each new TCP+TLS connection costs 1-3 RTTs: use connection reuse/pooling (`httpx.Client`, `requests.Session`).
- **Bandwidth-delay product**, TCP slow start, congestion control: large transfers ramp up gradually.
- **Compression** (gzip, brotli, zstd) trades CPU for bytes; embeddings and JSON compress well.
- **Batching** and **streaming** reduce per-request overhead and improve perceived latency (time to first token).
- **Tail latency**: p95/p99 matter more than averages; retries with jitter, hedged requests, timeouts, circuit breakers.
- **Back-pressure** and **rate limits**: protect services; clients should respect `429` and `Retry-After` with exponential backoff.
- Data locality: keep services, vector DB and GPUs in the same region/zone; cross-region adds tens of ms and egress cost.

# 05 - Networking: Cheatsheet

## Addresses and ports
| Range / port | Meaning |
|---|---|
| `127.0.0.1`, `::1` | loopback (this machine) |
| `0.0.0.0` | all interfaces (server bind) |
| `10/8`, `172.16/12`, `192.168/16` | private ranges |
| `169.254/16` | link-local |
| 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS | well-known |
| 5432 Postgres, 3306 MySQL, 6379 Redis, 27017 Mongo | databases |
| 6333 Qdrant, 9200 Elasticsearch, 11434 Ollama, 8000 vLLM/FastAPI, 8080 dev | AI stack |

CIDR: hosts = 2^(32-prefix) - 2. `/24` = 254, `/16` = 65,534, `/32` = single host. `/24` = mask `255.255.255.0`.

## HTTP quick card
| Method | Safe | Idempotent | Use |
|---|---|---|---|
| GET | yes | yes | read |
| HEAD | yes | yes | headers only |
| POST | no | no | create / action |
| PUT | no | yes | replace |
| PATCH | no | no* | partial update |
| DELETE | no | yes | remove |
| OPTIONS | yes | yes | CORS preflight |

| Status | Meaning |
|---|---|
| 200/201/202/204 | OK / created / accepted (async) / no content |
| 301/302/304 | moved / found / not modified |
| 400 | bad request |
| 401 / 403 | not authenticated / not allowed |
| 404 / 405 / 409 | not found / method not allowed / conflict |
| 413 / 415 / 422 | too large / bad media type / validation failed |
| 429 | rate limited (see `Retry-After`) |
| 500 / 502 / 503 / 504 | server error / bad gateway / unavailable / gateway timeout |

Useful headers: `Content-Type`, `Accept`, `Authorization: Bearer <token>`, `Cache-Control`, `ETag`, `Retry-After`, `X-Request-ID`, `X-Forwarded-For`, `Origin`.

## curl
```bash
curl -v URL                         # verbose (request + response headers)
curl -I URL                         # HEAD
curl -s URL | jq .
curl -X POST URL -H 'Content-Type: application/json' -d '{"a":1}'
curl -d @file.json URL -H 'Content-Type: application/json'
curl -H "Authorization: Bearer $TOKEN" URL
curl -F "file=@doc.pdf" URL         # multipart upload
curl -L URL                         # follow redirects
curl -fsS URL                       # fail on HTTP errors, quiet but show errors
curl -N URL                         # no buffering (SSE streams)
curl -o /dev/null -s -w '%{http_code} %{time_total}s\n' URL
curl --max-time 10 --retry 3 URL
curl --resolve host:443:1.2.3.4 https://host/
```

## Diagnose
```bash
ip addr   ip route   ping -c3 host   traceroute host   mtr host
dig +short example.com   dig @1.1.1.1 example.com   nslookup example.com
ss -tulpn   ss -tan | grep ESTAB   lsof -i :8000
nc -zv host 5432   nc -l 9000
openssl s_client -connect host:443 -servername host
tcpdump -i any -nn port 8000
```

## Error decoder
| Error | Think |
|---|---|
| Connection refused | nothing listening / wrong port / bound to 127.0.0.1 |
| Timed out | firewall, security group, routing, host down |
| Name not known | DNS |
| Reset by peer | server crashed / idle timeout / proxy limit |
| 502 | proxy cannot reach app or app crashed |
| 504 | app too slow; check timeouts |
| SSL error | expired, wrong host, missing chain, corporate proxy |
| Works with IP not name | DNS |
| Works locally not remotely | bind 0.0.0.0, firewall, port publish |
| Works on host not in container | `localhost` means the container |

## Debug order
1. IP up? 2. DNS resolves? 3. Port reachable? 4. Service listening on right interface? 5. Firewall/SG/NetworkPolicy? 6. TLS valid? 7. App response (curl -v, logs).

## Python snippets
```python
import socket, httpx
socket.create_connection(("host", 80), timeout=3)
with httpx.Client(timeout=10, headers={"Authorization": f"Bearer {tok}"}) as c:
    r = c.post(url, json={"a": 1}); r.raise_for_status(); data = r.json()
```
```python
# backoff on 429/5xx
for attempt in range(5):
    r = client.get(url)
    if r.status_code not in (429, 500, 502, 503, 504): break
    time.sleep(min(2 ** attempt, 30) + random.random())
```

## Docker networking
| Need | Use |
|---|---|
| publish port | `-p 8080:80` (host:container) |
| talk between containers | same user-defined network; use service name |
| container to host | `host.docker.internal` (or `--network host` on Linux) |
| server inside container | bind `0.0.0.0` |

## Security reminders
Default deny inbound; expose only 80/443; never expose DB/Redis/vector DB/Ollama publicly; HTTPS only; never disable TLS verification; validate/allow-list URLs the server fetches (SSRF); rate limit; log request IDs.

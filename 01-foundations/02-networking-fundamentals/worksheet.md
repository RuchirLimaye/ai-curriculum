# 05 - Networking: Worksheet

## Part A: Concepts
1. List the four layers of the TCP/IP model and one protocol for each.
2. How many usable hosts are in `10.20.30.0/26`? What is the broadcast address?
3. Is `172.20.5.9` private? Is `172.32.5.9`? Explain.
4. What is the difference between binding to `127.0.0.1` and `0.0.0.0`?
5. TCP vs UDP: give two use cases for each.
6. Describe the TCP 3-way handshake.
7. A DNS lookup returns an old IP after you changed the record. Why?
8. What is the difference between a CNAME and an A record?
9. Why is HTTP called stateless and how do apps keep state?
10. Which methods are idempotent? Why does it matter for retries?
11. Explain 401 vs 403 and 502 vs 504.
12. What does TLS provide? What does a certificate prove?
13. What is SNI and why is it needed?
14. L4 vs L7 load balancer.
15. What does a reverse proxy do for an AI API (name four things)?
16. Why do SSE/streaming responses sometimes appear all at once behind a proxy?
17. Why is `localhost:6333` inside a container not your host's Qdrant?
18. What is SSRF and how do you mitigate it?
19. Why must a TCP server handle partial `recv` data? What is "message framing"?
20. Why are p99 latencies more important than the average for an API?

## Part B: Hands-on
Use `curl`, `dig`, `ss`, `nc`, Python.
1. Show your IP addresses and default route. Which interface is the default?
2. `ping` and `traceroute` a public host; explain each hop line.
3. `dig +short A`, `AAAA`, `NS`, `MX` for a domain you know. What is the TTL (use `dig` without `+short`)?
4. Fetch `https://example.com` with `curl -v`; identify: TLS version, certificate subject, HTTP version, status, three response headers.
5. Use `curl -o /dev/null -s -w` to print status code and total time for 3 URLs.
6. Start `python3 -m http.server 8123`; find it with `ss -tulpn`; fetch it with `curl`; stop it.
7. Start it bound to localhost only (`--bind 127.0.0.1`) and to all interfaces (`--bind 0.0.0.0`). From another machine/container (or using your LAN IP), what changes?
8. With `nc`: start a listener on 9000 in one terminal, connect from another and chat.
9. Test whether TCP ports 22 and 5432 are open on your own machine using `nc -zv`.
10. Add `127.0.0.1 myapp.local` to `/etc/hosts` and `curl http://myapp.local:8123`.
11. Use `curl --resolve` to call `https://example.com/` forcing a specific IP.
12. Run MP5 `http_server.py` and send: valid GET, unknown path, wrong method, malformed request (`printf 'BAD\r\n\r\n' | nc 127.0.0.1 8080`). Record the status codes.
13. Use `openssl s_client` to view the certificate chain of a site; note expiry date.
14. Write a Python script with `socket` that sends a raw `GET /` to `example.com:80` and prints the status line (no libraries).
15. Using `httpx` (or `requests`), write a function `fetch_json(url)` with timeout, retries on 429/5xx with exponential backoff and jitter, and honouring `Retry-After`.
16. Compute the subnet plan: split `10.0.0.0/16` into 4 equal subnets; list their CIDRs and host counts.
17. Capture a few packets: `sudo tcpdump -i lo -nn port 8123 -c 20` while curling; identify SYN, SYN-ACK, ACK, and the HTTP request.

## Part C: Debug these
1. `curl: (7) Failed to connect to localhost port 8000: Connection refused`: list 4 causes.
2. `curl: (28) Connection timed out`: 3 causes.
3. Browser works, `curl` from server fails with `SSL certificate problem: unable to get local issuer certificate`.
4. App in Docker listens on `127.0.0.1:8000`; `docker run -p 8000:8000` still unreachable. Why?
5. API returns 502 only for requests that take over 60 s. Where do you look and what do you change?
6. Two containers on the default bridge cannot reach each other by name. Fix.
7. Many connections in `CLOSE_WAIT` on your service. What does it suggest?
8. Your LLM streaming endpoint prints tokens in one burst at the end when behind Nginx. Fix.
9. DNS works with `dig @8.8.8.8` but not with the system resolver. What do you check?

## Part D: Design
Draw (boxes/arrows) the network path for: a user in a browser calling `https://chat.example.com`, through DNS, CDN/WAF, load balancer, Kubernetes Ingress, API pods, a vector DB in a private subnet, and an external LLM API via NAT gateway. Mark where TLS terminates and which ports are open at each hop.

## Part E: Quick quiz
1. Default port of HTTPS? Of Postgres? Of SSH?
2. Which header carries a Bearer token?
3. Which status code for rate limiting?
4. What does `ss -tulpn` show?
5. Which record type holds the IPv6 address?

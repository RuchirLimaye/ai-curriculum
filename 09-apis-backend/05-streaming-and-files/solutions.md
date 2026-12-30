# 04 - Streaming and Files: Solutions

## A
1. SSE for one-way events/progress with HTTP; WebSocket for bidirectional interaction; job resource (202 + polling/webhook) for durable work that must survive disconnect/restart.
2. A blank line ends the event. `id` is the event cursor; browser sends it as `Last-Event-ID` on reconnect so server can replay if it has durable history.
3. Status and headers are already sent; only body bytes remain. Represent later failures with a documented SSE error event and telemetry.
4. Proxy buffers chunks until a threshold/end, defeating incremental delivery. Test through production-like proxy; measure first event arrival; disable buffering where supported.
5. Saves provider cost/resources and avoids orphaned work; cancellation cleanup must release model stream and connections.
6. Verify exact `Origin` against allowlist (and authenticate before accept); cookie-authenticated sockets are vulnerable to cross-site use.
7. It can be absent or lie; count actual received bytes and enforce limits at proxy and app.
8. They are client-supplied and may mismatch bytes, be spoofed, contain traversal characters or exploit parsers.
9. Generate server-side opaque storage names, store outside webroot, never join client filename into a path, and authorize tenant ownership for access.
10. It bounds memory and lets a slow socket impose backpressure; disconnect/slow consumer if the bound is exceeded.
11. A success `done` with usage/finish reason, or a terminal `error` event; never silently truncate.
12. Each worker only knows sockets connected to its own process. Shared pub/sub/event broker is required for cross-worker fanout.

## B
AP4 project implements SSE and secure bounded upload. WebSocket and download extensions should use the checklist in notes; production deployment requires an exact Origin/auth policy and object storage.

## C
Threats: `../` path traversal, absolute paths, overwrite/collision, symlink race, memory exhaustion from full read, MIME spoofing, parser exploit, malware, public static serving, tenant data leak, disk exhaustion. Mitigate with streaming size cap at ingress+app, opaque generated key, exclusive/temp file outside web root, magic/parser validation, scan/quarantine, authorization, retention and monitoring; test traversal names, oversized bodies, spoofed signature, parallel duplicate filenames, tenant access and cleanup. MIME is an untrusted header and says nothing authoritative about uploaded bytes.

## D
1. `text/event-stream`.
2. 1009.
3. Opaque random key + outside webroot; size/signature validation; authorization; malware scan (any two).
4. 202 Accepted.

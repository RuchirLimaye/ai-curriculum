# 04 - Streaming, WebSockets and Files: Notes

Goal: design APIs that deliver incremental output and transfer files without holding unbounded data in memory. Build safe token/event streams and controlled upload/download endpoints.

## 1. Streaming vocabulary
- **Streaming response**: headers go first, then body chunks; once headers are sent, status/headers cannot be changed.
- **SSE (Server-Sent Events)**: server-to-client one-way event stream over HTTP; reconnect support and event IDs; browser `EventSource` uses GET.
- **WebSocket**: long-lived, bidirectional framed connection after HTTP Upgrade; application owns auth, heartbeats, reconnects and backpressure.
- **Chunked transfer** (HTTP/1.1) / streaming bodies transfer progressively; `Content-Length` may be unknown.

Choose normal JSON for small/final answers, SSE for progress/token deltas, WebSocket for interactive bidirectional messages, and durable job polling/webhooks for work that must outlive a connection.

## 2. SSE event format and client behavior

Wire format: UTF-8 lines separated by blank line. Fields: `event:`, `data:`, `id:`, `retry:`; comments begin `:` and can be keepalives. Data may be multiple `data:` lines. Serialize JSON compactly; never interpolate untrusted strings into raw SSE fields.

```text
event: token
id: 17
data: {"text":"Hello"}

event: done
data: {"usage":{"output_tokens":2}}

```
Response headers: `Content-Type: text/event-stream`, `Cache-Control: no-cache`, proxy buffering disabled (e.g. `X-Accel-Buffering: no`). Flush each event; intermediaries may buffer. Use `StreamingResponse` or `sse-starlette.EventSourceResponse`.

- Browser `EventSource` reconnects automatically; `Last-Event-ID` can resume if server keeps a replayable event log. A non-durable stream cannot promise replay.
- Native EventSource supports GET and limited headers; use secure same-site cookies, or fetch-stream with bearer headers. Never put long-lived bearer tokens in URLs.
- Handle disconnect (`request.is_disconnected()` / generator cancellation), release upstream model stream and resources.
- Emit named `error`/`done` events. HTTP status cannot be changed once the stream starts; stream errors need an in-band terminal event.

## 3. LLM token streaming

```python
async def stream_answer(prompt: str):
    try:
        async for token in model.stream(prompt):
            yield {"event": "token", "data": json.dumps({"text": token})}
        yield {"event": "done", "data": "{}"}
    except asyncio.CancelledError:
        await model.cancel()
        raise
    except Exception:
        logger.exception("generation failed")  # avoid logging prompt/secrets by default
        yield {"event": "error", "data": json.dumps({"code": "generation_failed"})}
```
Send metadata first (`request_id`, model alias, accepted parameters); later chunks contain incremental text/tool events; final event carries usage/finish reason. Consider heartbeat comments for proxy idle timeouts. Do not promise token-level latency until measured end-to-end (model, buffering, network).

## 4. WebSocket lifecycle and security

1. HTTP Upgrade handshake -> authenticate -> validate Origin -> accept -> receive/send frames -> close with code/reason.
2. Authenticate before `accept`; authorize each requested resource/action (a valid connection is not unrestricted access).
3. Validate `Origin` against exact allowed web origins to prevent cross-site WebSocket hijacking; browsers attach cookies automatically.
4. Apply connection, message-size, rate and idle limits. Validate every JSON message against a schema; reject unsupported/binary frames where not expected.
5. Use ping/pong heartbeat and idle timeout; close on shutdown. Persist critical work outside a socket.
6. Backpressure: cap outbound queue; disconnect a persistently slow consumer instead of unbounded buffering. Serialize writes per connection.
7. Close codes: 1000 normal, 1001 going away, 1008 policy violation, 1009 too large, 1011 server error. Avoid sensitive close reasons.
8. Multi-worker broadcast requires pub/sub or a shared broker; process-local connection lists do not cross replicas.

## 5. Uploads: limits and validation

- Configure maximum request body at ingress and application; a declared `Content-Length` is only an early check (may be absent/false).
- Stream bytes in bounded chunks; count actual received bytes and abort at limit. Avoid `await upload.read()` for unbounded input.
- Treat filename and MIME type as untrusted. Generate storage key; store original display name only after safe normalization. Never concatenate user filename into a filesystem path.
- Validate allowlisted file signature (magic bytes), extension/type consistency, parseability and archive expansion limits. MIME is not proof of content.
- Store outside webroot or in object storage; use quarantine + malware scanning for production; apply encryption/retention/access rules.
- Avoid path traversal, symlink races, decompression bombs, polyglot files, and resource exhaustion. Use atomic temp-to-final move only after validation.
- Do not trust client-supplied document IDs; enforce tenant ownership during every read/delete.

## 6. Downloads and range requests

Use `FileResponse`/object-storage signed URLs, set safe `Content-Disposition: attachment`, correct media type, `X-Content-Type-Options: nosniff`, and authorization before opening the object. If inline preview is necessary, isolate origin and sanitize. Support `Range` only if storage/backend supports it; test 206, `Content-Range`, invalid range 416. Avoid exposing storage paths and internal bucket keys.

## 7. Streaming request body

For very large uploads, ASGI `request.stream()` yields request body chunks without whole-body buffering; enforce count while reading and handle disconnect. Multipart parser may spool to disk; configure limits. Reverse proxy/server defaults may still buffer, so test full deployment path. Prefer resumable multipart object-store uploads for very large media.

## 8. Backpressure and resource budgets

A producer can emit faster than client/network consumes. Bound queues and token buffers, await send, cap stream duration and output tokens, and cancel upstream work on disconnect. Account for simultaneous streams, not just request count. Streaming occupies a worker/task and connection for the duration; implement per-user quotas and admission control.

## 9. Observability and testing

Measure time-to-first-byte/token, inter-event gap, total duration, bytes/tokens, disconnects, active streams, error terminal events and upstream cancellation. Avoid logging full prompt/content and signed URLs.

Tests should assert exact content type, event framing/order, terminal event, cancellation cleanup, upload size rejection while streaming, fake signature acceptance/rejection, generated storage name, path traversal resistance and authenticated access. Use an ASGI client for route tests and a real proxy/integration test for buffering behavior.

## 10. Decision guide
| Requirement | Pattern |
|---|---|
| Incremental one-way progress/token updates | SSE |
| Bidirectional low-latency interaction | WebSocket |
| Long-running durable work | 202 + job resource/status (AP7) |
| Small file | multipart + server size/type validation |
| Large/resumable file | presigned object-store multipart + finalize/scan API |
| Reconnect and replay | durable event log + SSE `id` / `Last-Event-ID` |

## 11. Common mistakes
- Returning JSON list of all tokens after generation (not streaming).
- Starting provider stream before auth/quota validation.
- Setting headers but forgetting to disable proxy buffering.
- Sending `yield`ed raw user text without JSON escaping.
- Continuing model generation after client disconnect.
- Reading whole upload into RAM or trusting extension/MIME.
- Serving uploads from app's static directory.
- Using WebSocket for a durable job and losing work on disconnect.
- Catching all errors and reporting stream success; include final `done`/`error` contract.

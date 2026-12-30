# 04 - Streaming and Files: Cheatsheet

## SSE
```python
from fastapi.responses import StreamingResponse
import json

async def events():
    yield f"event: token\ndata: {json.dumps({'text': 'hi'})}\n\n"
    yield "event: done\ndata: {}\n\n"

return StreamingResponse(events(), media_type="text/event-stream", headers={
    "Cache-Control": "no-cache", "X-Accel-Buffering": "no",
})
```
Fields: `event`, `data`, `id`, `retry`; blank line ends event; `: comment` heartbeat. Errors after headers are in-band terminal events. Cancel upstream when client disconnects.

## WebSocket checklist
- Authenticate before accept; exact Origin allowlist; authorize each action.
- Schema-validate messages; max bytes/rate/idle/connection count; ping/pong.
- Bounded outbound queue; serialize sends; clean shutdown; shared pub/sub for multi-worker.
- Codes: 1000 normal, 1001 going away, 1008 policy, 1009 too large, 1011 server error.

## Upload security
- Enforce ingress + app limit; count received bytes, not just `Content-Length`.
- Never trust filename/MIME/extension; random storage key; store outside webroot.
- Validate magic bytes and parser; quarantine/scan; prevent path traversal/decompression bombs.
- Authorize tenant ownership on every operation; avoid exposing storage paths.

## Download
`FileResponse` / signed object URL; safe `Content-Disposition`; `X-Content-Type-Options: nosniff`; authorize before open. Test Range/206 if supported.

## Metrics / tests
TTFB, TTFT, event gap, stream duration, bytes/tokens, active streams, disconnects, cancellation, terminal error. Test framing/order, disconnect cleanup, size limits, signature mismatch, traversal and auth.

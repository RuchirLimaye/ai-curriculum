# 04 - Streaming and Files: Worksheet

## A. Concepts
1. When choose SSE vs WebSocket vs job polling?
2. Which SSE line terminates an event? Explain `id` and `Last-Event-ID`.
3. Why can you not send HTTP 500 after streaming has begun?
4. What is proxy buffering and how detect it?
5. Why must LLM work be cancelled when a client disconnects?
6. What security check prevents cross-site WebSocket hijacking?
7. Why is `Content-Length` insufficient for upload limits?
8. Why are filename, MIME and extension untrusted?
9. How do you prevent path traversal and storage disclosure?
10. What is a bounded outbound queue for?
11. Which events should a token stream finish with?
12. Why can local WebSocket broadcast fail with multiple workers?

## B. Coding
1. Create an SSE route emitting `meta`, 3 `token` events and `done`; include request ID and monotonically increasing IDs.
2. Add disconnect cancellation; fake model records `cancel()` and test it.
3. Add a WebSocket endpoint with exact Origin check, authentication-before-accept, schema validation and close codes.
4. Add a streamed multipart upload with actual-byte cap, generated filename, PDF/PNG magic validation, outside-webroot storage, and cleanup on error.
5. Add authorized download with attachment headers; test tenant mismatch returns 404.
6. Add maximum stream duration and token count; emit terminal error if budget exceeded.
7. Write a test that confirms SSE yields an event before the producer finishes (not a buffered JSON response).

## C. Threat review
Review an endpoint that does `path = UPLOAD_DIR / upload.filename; path.write_bytes(await upload.read())`. List threats, mitigations and tests. Explain why checking `upload.content_type == 'application/pdf'` is not sufficient.

## D. Quick quiz
1. SSE media type?
2. WebSocket close code for too-large message?
3. Name two security controls for upload storage.
4. Which HTTP status commonly starts a durable async job?
